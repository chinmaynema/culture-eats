# culture eats — website

Source for https://www.cultureeats.co. Every push to `main` rebuilds and publishes the site automatically (GitHub Actions → GitHub Pages).

## Add a new blog post

1. On GitHub, open the `posts` folder and click **Add file → Create new file**.
2. Name it like `my-new-post-title.md`. The file name becomes the web address: `cultureeats.co/post/my-new-post-title/`.
3. Paste this at the top, then write the post below it in plain text:

```
---
title: My new post title
date: 2026-12-08
categories: Culture Foundations
image: photo-1522071820081-009f0129c71c
image_alt: Short description of the photo
description: One or two sentences (under 160 characters) that Google shows under the title
---

First paragraph of the post...

## A sub-heading

- a bullet point
- **bold text**, *italic text*, [a link](/contact/)

> A quote
>
> <cite>Who said it</cite>
```

4. Optional, for Google: add a `seo_title:` line if you want the title in search results to differ from the post's heading.
5. Click **Commit changes**. The site updates in about a minute.

**Categories** in use: Culture Foundations, Values & Behaviours, Communication, Rituals & Habits, Team & Engagement, Performance & Growth, Measuring Culture. Separate several with commas. A new name automatically creates a new category page.

**Images**: open any photo on unsplash.com, click **Download → copy image address**, and take the `photo-…` part of the link. You can also upload your own image into `assets/img/` and use `/assets/img/your-file.jpg`.

## Other edits

- Contact details, LinkedIn links and page photos live in `site.json`.
- Page text lives in `build.py`. Search for the sentence you want to change.
- Colours and fonts live in `assets/css/style.css`.
