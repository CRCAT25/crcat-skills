# Packaging, upload, afterwards

This file wins over the older `oneshot-3d-science-film/references/publish-studio.md` (which still has useful selectors, but says synthetic content "No" and no 4K: both out of date).

## Needs the user's yes, each one by itself

Publishing or scheduling with day and hour · thumbnail and title · pinned comment (show the wording) · "Video có liên quan" on the Shorts · end screen of the previous video · A/B test · vidIQ credits · permanent deletion.

## Title, thumbnail, description

- vidIQ above 80. "Nếu loài người biến mất thì sao?" got 81. The plain question people would type beats a clever line.
- Thumbnail scores without spending credits: drop the picture into the thumbnail field in Studio, read the vidIQ number, then "Huỷ thay đổi". Measured on one subject: no text 19, one line 38, three lines 48, close crop with two lines 65, **big dog face with short text 90**. A face filling the frame + two short lines + one strong contrast.
- The user may still prefer their own picture (here a Gemini image, score 48). Say the score once, then do what they chose.
- Text on a picture: `_kit/thumbtext.py` (the usage line is in the file). Gemini mark at the lower right of the user's own picture: `_kit/tools/xoalogo_gemini.py <picture> <out prefix> <proof.jpg>` gives four versions; look at the proof and take the cleanest.
- Description: what happens in the video, honest numbers from `fact-check.md`, chapters, "muốn xem gì tiếp?", three hashtags. No credits section, except a line a licence demands (CC BY model or photo).
- Full tag list on the long video **and** on every Short.

## Upload (Chrome, Studio; never the API)

1. Check that Studio shows the right channel. Other sessions share this Chrome: ask them first.
2. Over 10 MB: small CORS server on 127.0.0.1 → `fetch` in the page → `DataTransfer` into the file input. Stop the server afterwards. Do not reload during the upload.
3. Title and description with `execCommand('insertText')`. Not for kids. Playlist. Paid promotion no. **Altered or synthetic content: "Có"**. Tags.
4. Monetisation on, ad suitability answered truthfully ("Sự kiện nhạy cảm" is the first choice inside its section).
5. Subtitles inside the upload dialog; afterwards check the "Bản dịch nháp" tab, they can stay a draft.
6. Schedule: date first, then triple-click the time, wait, type, wait, Return, **read it back**. Long video 11:00, Shorts 11:01, 11:02.
7. Selectors and traps in detail: memory `youtube-upload-large-file`.

## After it is public

- Open all links from outside Studio: public, 4K there, subtitles there, thumbnail right.
- Then the pinned question, related video on the Shorts, end screen of the previous video — after the yes.

## Delivery and cleaning

- `videos/<Tiêu đề>/`: mp4, srt, thumbnail, Shorts, publish.md. `cmp` each copy.
- Only when the video is public: renders (`shots/`, `shots540/`, `blender/out`, stills, exports) into `~/.Trash/<name>-<date>`. Keep scripts, `audio/` (other videos reuse `audio/music`), sources, notes.
- Stop the review server you started. Update the episode memory, `NOTES.md`, and this skill.
