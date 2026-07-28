# 🤖📸📃 Exam Automation

This is a Python/Playwright CLI tool I used for a freelance that involves screenshotting online exam questions and answers. Largely automation in nature, this project also involves DOM manipulation.

## ⚠️ Note!

This project was created for my personal use. It was only intended to be used for the specific website I worked on. Treat the repo as documentation. Thx! 

## 🤔💭 Why build this project?

As stated above, this was meant for a specific task. The nature of my former work is repetitive and eventually gets monotonous. I was given a set of exams with a 3-5 day deadline per week. An exam usually contains hundreds of pairs of questions and answers. If your hands are slow, you'd easily burn yourself out for a day and the given batch would still not be finished. After the first batch, I immediately thought how I can make it easier for myself. Thus, with this opportunity came another.

## ⚡ Manual vs. Automated 1 vs. Automated 2

### 🐢 Manual

Without automation, my routine for a single exam looked like this:
1. Adjust filters on the website (job-specific)
2. Screenshot the question then crop within the bounds of the element that holds the text.
3. Paste the captured question into the company's docx template.
4. Click a certain button to show the prompt that displays the answer.
5. Screenshot and crop the answer. Sometimes, the answer is long and the `<div>` element becomes scrollable. So, I would scroll everytime the answer is clipped.
6. Paste the captured answer below the captured question. If the answer is only partial, I'd repeat the previous step until the entire answer can be displayed.
7. Save the docx named with a specific format.
8. Make a copy of that docx and delete all answers. This is essentially a questions-only version.
9. This questions-only docx will also be saved with a different title.
10. Save both docx files as pdf versions. I should now have 4 files.

This seems reliable since you can check on the screenshots with your eyes as you go. But there are three glaring problems with this approach:
- Hundreds of exams with unpredictable number of items mean more hours spent on a task.
- Since screenshots are cropped, The image resolution is limited by the screen resolution. This can result in blurry texts and unclear diagrams if any.
- Humans can't crop screenshots with consistent widths manually, so the text across multiple images will look uneven and unaligned with the others.

### 🐇 Automated 1

I figured that if even one aspect gets automated, the workflow would significantly improve. Thus, I planned on eliminating the need to screenshot and crop images. I searched for possible solutions and that was when I discovered **Playwright**, which can automate browser functions such as screenshotting. My routine now looks like this:

1. Adjust filters manually.
2. Run this script.
3. Input the name of the folder where I would save the images.
4. Wait for the script to end.
5. Copy and paste the questions and answers in order onto the docx template.
6. Create a questions-only version and delete the "answers" portions.
7. Save both docx files as pdf.

This simple setup is a game-changer. Because I configured the script to screenshot based on DOM element, the photos now look crisp and consistent. The bounds of the photos are next to the edges of the typeface which makes the collective photos aligned perfectly. However, this version still forces me to paste photos manually and does not consider tall answers so I'd have to manually screenshot and crop them if there were. And there were many...

### 🚀 Automated 2

This phase was a very humbling experience because a lot of what I knew about the DOM was disproven quickly. I spent most of my time solving how I can successfully capture long answers consistently. I also took the liberty in migrating from Google Docs to Microsoft Word because I used **python-docx** to generate the company template and paste the images there programatically. The hours of manual testing and debugging yielded great results evident in my routine:

1. Apply filters manually.
2. Run the script.
3. Input the name of the folder where I'd save the photos and the generated files.
4. Wait for the script to finish.
5. _(Optional)_ Check each file manually. I do this during testing.
6. Save both docx files as pdf.

Through this update, the slowest part of manually copying and pasting is effectively removed. In my experience, the wait time for the script does not exceed above 2 minutes. Now, majority of the time spent is now on checking. 

## 💻 Output comparison

Let's compare how the manual method of copying and pasting cropped screenshots fares against the automated process. We'll use two files - a question-and-answer version and a question-only version.

This is the time I spent on making each file manually on Google Docs:

| Question and Answer | Questions Only |
| --- | --- |
| <img src="public/question_answer.png"> | <img src="public/question_only.png"> |
| **Total time: 44 minutes** | **Total time: 4 minutes** |

And here's a video demo on the automated process:

https://github.com/user-attachments/assets/48ba136b-d53e-4003-afd9-c3bc5ffcee42

## How I set it up

1. Install Python 3.10+.
2. Create and activate a virtual environment.
3. Install the project dependencies:

   ```bash
   pip install playwright pillow python-decouple
   playwright install chromium
   ```

4. Do these in any order:
- Setup config/config.json with the following values:
   ```
      {
         "company_name": "Name that will appear on the cover page and footer of the succeeding pages",
         "header_brand": "Name that will appear on the header of the succeeding pages",
         "subject": "Subject"
      }
   ```

- Create `.env` and set these values. Check `.env.example` for reference:
   - `ENDPOINT_URL=http://127.0.0.1:9222`
   - `EXECUTABLE_PATH` for your Brave or Chrome binary if you want to keep it documented in `.env`
   - `PROFILE_PATH` to your Chrome or Brave user data folder
   - `TARGET_URL` to the filtered exam page, or leave it blank and navigate manually
   - `WEBSITE_URL` is the website's URL. The website shall remain anonymous due to work reasons.
   - `OUTPUT_DIR` if you want a custom output folder; otherwise the script prompts for a folder under `outputs/`
   - `MODAL_SETTLE_MS` if the page needs extra time to render

5. Start your Chromium-browser with remote debugging (CDP browser session) enabled.
   - On Windows, you can use `launch.bat`.
   - The script expects an open specific website tab.

## Run

```bash
python first_test.py
```

Press **ENTER** when the target page is ready. Screenshots will be written into the output folder (`OUTPUT_DIR`) configured in `.env`. If `OUTPUT_DIR` is blank, the script will ask you for a folder name and save into `outputs/<name>`.
