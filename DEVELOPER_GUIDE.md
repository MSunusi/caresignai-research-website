# Research website: developer guide

A separate, static website for our research on Nigerian Sign Language, Hausa Sign Language and other indigenous sign languages. Plain HTML, CSS and JavaScript: no framework and no build step. It is hosted with GitHub Pages from this repository; every push to `main` updates the live site.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole page: title band, video, overview, languages, survey findings, publications, people, how we work, get involved, and a "Project facts" sidebar |
| `css/style.css` | All styles and mobile layouts |
| `js/main.js` | Mobile menu, footer year, and no autoplay for visitors who choose "reduce motion" |
| `images/team/` | Square team photos (600 × 600 px) |
| `media/zulkifil-welcome.mp4`, `-poster.jpg`, `.en.vtt` | The welcome video in NSL (no sound), its still image and its English captions |
| `tools/avatar_render.py` | An older script that draws a simple avatar video; not used on the page now |

The layout follows university project pages (for example KTH's SIGNBOT page): title, media, overview, publications, people with photo, role and affiliation, and a facts box with the principal investigator, languages, funding and contact.

## Common edits

- **Add a photo for a collaborator.** Save a square photo (at least 600 × 600 px, face near the top) as `images/team/firstname-lastname.jpg`. In `index.html`, find that person's `<span class="initials">` and replace it with `<img src="images/team/firstname-lastname.jpg" alt="Portrait of Full Name" width="600" height="600" loading="lazy">`.
- **Add a person.** Copy one `<div class="person">` block inside the right group (Principal investigator, Core team or Collaborators).
- **arXiv link.** Replace `<span class="pill">arXiv link coming soon</span>` with `<a href="ARXIV_ABSTRACT_URL" target="_blank" rel="noopener">arXiv</a>`.
- **New publication.** Copy one `<li>` in the `<ol class="pubs">` list.
- **Progress on a language.** Add `class="done"` to a step in its `<ol class="progress">`.
- **Last updated date.** Change it in the footer when you publish changes.

## The welcome video

The page opens with Zulkifil Aminu Adam, our Deaf community lead, introducing the project in Nigerian Sign Language. He recorded it for the website and agreed to its publication. The file has **no sound track**; the English text is shown as captions (`media/zulkifil-welcome.en.vtt`) and written out in full below the video.

- **Change caption timing or text:** edit the times and lines in the `.vtt` file. The times were estimated from the signing; Zulkifil should confirm them.
- **Replace the video:** remove the sound first, so the page never plays audio: `ffmpeg -i new.mp4 -map 0:v:0 -c:v copy -an -movflags +faststart media/zulkifil-welcome.mp4`, make a poster with `ffmpeg -ss 5 -i new.mp4 -frames:v 1 -q:v 3 media/zulkifil-welcome-poster.jpg`, then update the captions.
- Contributors' dataset videos are never put on this site; only people who recorded a video for the site and agreed to it appear here.

## Avatar videos (not used on the page now)

`tools/avatar_render.py` draws a simple avatar from hand keyframes (`python3 tools/avatar_render.py media/new-sign.mp4`; needs Python 3 with OpenCV and NumPy, and ffmpeg).

**Better avatars later.** For realistic 3D avatars, the STS mocap project (Swedish Sign Language) records signers in a motion-capture suit, saves the motion as BVH files, and renders it on an Unreal Engine MetaHuman. A cheaper route for us: estimate body, hand and face keypoints from our videos with MediaPipe Holistic, convert them to BVH, and retarget them to a free avatar in Blender. Have Deaf reviewers check every avatar sign before it is published.

## Accessibility rules (please keep)

- Every photo has `alt` text; the video has controls, a caption and no sound.
- Keep the "Skip to content" link and visible focus outlines.
- Keep text contrast high and test on a phone and with the keyboard only.
- When a signed introduction is recorded with consent, add it near the top with captions.

## Facts on the page

| Claim | Source |
| --- | --- |
| 48 datasets, 16 of 54 countries, 83% isolated signs, median 6.5 signers, 8 (17%) downloadable, median score 4 of 16 | Our survey paper (abstract) |
| Hausa Sign Language: one small image dataset (Hassan et al., 2017) | Our survey paper, Section 4.2 and Table 7 |
| Yoruba and Bura Sign Language are sign languages of Nigeria | Our survey paper, Table 4 |
| Names and affiliations of the people | Author list of our survey paper |
