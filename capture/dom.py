from playwright.async_api import Page, Locator

from capture.screenshot import screenshot_mark_scheme_item

# DOM-related operations
async def get_uuids(page):
  return await page.evaluate("""
  [...document.querySelectorAll('[id]')]
  .map(el => el.id)
  .filter(id => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(id))
  """)

async def get_card(page, uuid) -> Locator:
  # Locate wrapper and inner card by their stable IDs
  return page.locator(f'[id="{uuid}-question-content"]')

async def get_question(card):
  return card.locator('div.MuiBox-root.css-1kkjirn')

async def click_mark_scheme_btn(question):
  mark_scheme_btn = question.locator('[data-analytics-name="clickMarkScheme"]')
  await mark_scheme_btn.click()
  
async def click_expand_btn(page):
  expand_btn = page.locator('div.MuiBox-root.css-c03fpl')
  await expand_btn.click()

async def get_mark_scheme(page: Page):
  mark_scheme = page.locator('#__PW_CAPTURE_ROOT__')
  await mark_scheme.wait_for(state="visible")
  
  mark_scheme_children = await mark_scheme.locator("div.css-5nr4ri.css-1ma9zj9 > *").all()
  return mark_scheme_children

# Operations for traversing the specific DOM subtree for mark scheme
# Remove `elementIndex`, `elementKey`, and `space` in the future. They're only for logging purposes
async def get_element_tag_and_box(element: Locator, elementIndex:int, page:(Page|None)=None, elementKey:str="", space:str="") -> dict:
  await element.scroll_into_view_if_needed()
  tag_name = await element.evaluate("element => element.tagName")
  
  # Can potentially be a container for an <img> element. But it can also be a <span>
  # `data-directive-kind` is a custom HTML attribute. Used to check if "center > p > img"
  if tag_name == "CENTER" and await element.get_attribute("data-directive-kind") == "container":
    # Can contain a <p> or <table>
    temp = await element.locator("> *").evaluate("element => element.tagName")
    if (temp == "P"): 
      await element.locator("p > *").wait_for(state="visible")
  
  bounding_box = await element.bounding_box()
  
  # Treat as None because this element will not be seen
  if (bounding_box["height"] == 0 or bounding_box["width"] == 0):
    bounding_box = None
  
  print(f"{space}{elementKey}[{elementIndex}] ->", tag_name)  
  return {"tag_name": tag_name, "bounding_box": bounding_box}  

async def traverse_and_screenshot_items(output_dir, num, children, page: Page):
  # This logic will be changed, hence separated from function above
  # The argument `page` is VERY IMPORTANT to bypass the limitations of capturing an entire list element
  LONG_CONTENT_THRESHOLD = 500  # in px
  
  # Get viewport height
  VIEWPORT_HEIGHT = await page.evaluate("window.innerHeight")

  for i, iElement in enumerate(children):
      iElementProperties = await get_element_tag_and_box(iElement, page=page, elementIndex=i, elementKey="i")
      if iElementProperties["bounding_box"] is None:
        print(f"(⚠️ Warning): No bounding box detected for i[{i}] element.")
        continue

      if iElementProperties["tag_name"] in ("OL", "UL"):
          for j, jElement in enumerate(await iElement.locator("> li").all()):
              
              jElementProperties = await get_element_tag_and_box(jElement, page=page, elementIndex=j, elementKey="j", space="  ")
              if jElementProperties["bounding_box"] is None:
                print(f"No bounding box detected for j[{j}] element.")
                continue

              # j-element can have an <ol>/<ul> inside, so get all its elements
              if jElementProperties["tag_name"] == "LI":
                  for k, kElement in enumerate(await jElement.locator("> *").all()):
                      kElementProperties = await get_element_tag_and_box(kElement, page=page, elementIndex=k, elementKey="k", space="    ")
                      if kElementProperties["bounding_box"] is None:
                        print(f"No bounding box detected for k[{k}] element.")
                        continue
                      
                      if kElementProperties["tag_name"] in ("OL", "UL"):
                          for l, lElement in enumerate(await kElement.locator("> li").all()):
                            lElementProperties = await get_element_tag_and_box(lElement, page=page, elementIndex=l, elementKey="l", space="      ")
                            if lElementProperties["bounding_box"] is None:
                              print(f"No bounding box detected for l[{l}] element.")
                              continue

                            path = output_dir / f"q{num}_answer_{i + 1}_{j + 1}_{k + 1}_{l + 1}.png"
                            await screenshot_mark_scheme_item(str(path), page, iElementProperties["bounding_box"], lElementProperties["bounding_box"])
                      else:
                          path = output_dir / f"q{num}_answer_{i + 1}_{j + 1}_{k + 1}.png"
                          await screenshot_mark_scheme_item(str(path), page, iElementProperties["bounding_box"], kElementProperties["bounding_box"])
              else:
                  path = output_dir / f"q{num}_answer_{i + 1}_{j + 1}.png"
                  await screenshot_mark_scheme_item(str(path), page, iElementProperties["bounding_box"], jElementProperties["bounding_box"])
      else:
          path = output_dir / f"q{num}_answer_{i + 1}.png"
          await screenshot_mark_scheme_item(str(path), iElement)
  

async def keypress_esc(page: Page):
  await page.keyboard.press("Escape")
  await page.wait_for_timeout(400)

async def clone_mark_scheme_element(page: Page):
  await page.evaluate("""
    () => {
        // Remove old clone if exists
        const old = document.getElementById('__PW_CAPTURE_ROOT__');
        if (old) old.remove();

        // Original content
        const original = document.querySelector(
            'div.MuiGrid-root.MuiGrid-item.MuiGrid-grid-xs-12.MuiGrid-grid-md-12.css-9jsnjv div.css-5nr4ri.css-1ma9zj9'
        );

        // Clone it
        const clone = original.cloneNode(true);

        // Wrapper
        const wrapper = document.createElement('div');
        wrapper.id = '__PW_CAPTURE_ROOT__';

        wrapper.style.position = 'absolute';
        wrapper.style.top = '0';
        wrapper.style.left = '0';
        wrapper.style.zIndex = '999999';

        wrapper.style.background = 'white';

        wrapper.style.width = String(Math.floor(original.offsetWidth - 400)) + 'px';

        wrapper.style.height = 'auto';
        wrapper.style.maxHeight = 'none';
        wrapper.style.overflow = 'visible';

        wrapper.appendChild(clone);

        document.body.appendChild(wrapper);
    }
    """)
  
async def remove_cloned_mark_scheme(page: Page):
  await page.evaluate("""
  () => {
      const el = document.getElementById('__PW_CAPTURE_ROOT__');
      if (el) el.remove();
  }
  """)   
  