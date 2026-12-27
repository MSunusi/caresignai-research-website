# Research website: developer guide

A separate, static website for our research on Nigerian Sign Language, Hausa Sign Language and other indigenous sign languages. Plain HTML, CSS and JavaScript: no framework and no build step. It is hosted with GitHub Pages from this repository; every push to `main` updates the live site.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole page: title band, video, overview, languages, survey findings, publications, people, how we work, get involved, and a "Project facts" sidebar |
| `css/style.css` | All styles and mobile layouts |
| `js/main.js` | Mobile menu, footer year, and no autoplay for visitors who choose "reduce motion" |
| `images/team/` | Square team photos (600 × 600 px) |
| `media/nsl-sign-avatar.mp4` and `-poster.jpg` | The avatar video and its still image |
| `tools/avatar_render.py` | The script that draws the avatar video (see below) |

The layout follows university project pages (for example KTH's SIGNBOT page): title, media, overview, publications, people with photo, role and affiliation, and a facts box with the principal investigator, languages, funding and contact.

## Common edits

- **Add a photo for a collaborator.** Save a square photo (at least 600 × 600 px, face near the top) as `images/team/firstname-lastname.jpg`. In `index.html`, find that person's `<span class="initials">` and replace it with `<img src="images/team/firstname-lastname.jpg" alt="Portrait of Full Name" width="600" height="600" loading="lazy">`.
- **Add a person.** Copy one `<div class="person">` block inside the right group (Principal investigator, Core team or Collaborators).
- **arXiv link.** Replace `<span class="pill">arXiv link coming soon</span>` with `<a href="ARXIV_ABSTRACT_URL" target="_blank" rel="noopener">arXiv</a>`.
- **New publication.** Copy one `<li>` in the `<ol class="pubs">` list.
- **Progress on a language.** Add `class="done"` to a step in its `<ol class="progress">`.
- **Last updated date.** Change it in the footer when you publish changes.

## The avatar video

The video shows an avatar, not a real person. It imitates the hand movement of one sign from our NSL collection (NSL_0061): hand positions were read by eye at 14 moments of the original recording and the avatar moves smoothly between them. The original recording is **not** in this repository and must never be added: contributors' videos are published only with their consent.

To make an avatar for another sign, copy `tools/avatar_render.py`, change the keyframes list `K` (time, right hand, left hand, face), and run:

```
python3 tools/avatar_render.py media/new-sign.mp4
```

It needs Python 3 with OpenCV and NumPy, and ffmpeg.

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
