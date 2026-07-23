from playwright.async_api import Page


async def screenshot_question(output_dir, num, element):
    path = output_dir / f"q{num}_question.png"
    await element.screenshot(path=str(path))


async def screenshot_mark_scheme_item(
    path,
    obj,
    super_bounding_box: (dict | None) = None,
    child_bounding_box: (dict | None) = None,
):
    # If obj is a Page
    if isinstance(obj, Page):
        await obj.screenshot(
            path=str(path),
            clip={
                "x": super_bounding_box["x"],
                "y": child_bounding_box["y"],
                "width": super_bounding_box["width"],
                "height": child_bounding_box["height"],
            },
        )
    else:
        await obj.screenshot(path=str(path))
