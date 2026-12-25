# Draft roadmap post

This is a draft. It has not been posted.

There is already an open request on the NOMAD roadmap: [Audio book container under apps](https://roadmap.projectnomad.us/posts/77/audio-book-container-under-apps). This is written as a comment for that request, to avoid opening a duplicate.

---

I tested Audiobookshelf as a custom app on NOMAD 1.36.1 and it works well. The settings and a draft catalog entry are here: https://github.com/jaycollett/nomad-audiobookshelf

**Setup:** the image is pinned to `ghcr.io/advplyr/audiobookshelf:3.0.1`, which is published for x86-64 and 64-bit ARM. I only tested x86-64. It uses one port and four folders under NOMAD storage, with no extra containers and no environment variables. Books and podcasts go under `media`, so File Browser can reach them.

**What I tested:** I installed it from the Supply Depot, scanned in a short LibriVox recording and streamed it in the browser, including seeking. Accounts, books and listening progress survived a restart, an edit, and deleting and reinstalling the app from NOMAD. Moving from 2.39.0 to 3.0.1 by changing the image version kept the account.

**Offline:** I ran the same image in a container with no network. It started, let me sign in, streamed, saved progress and scanned in a new book. Looking up book details online and downloading podcasts need the internet. A lookup takes 20 to 35 seconds to give up when offline, and nothing else breaks.

**Resources:** about 75 MB of memory idle and 155 MB at peak with one short book. The image is about 650 MB. I haven't tested a large library or the mobile apps.

**Why it fits:** Jellyfin can play audio files, but Audiobookshelf is built for long recordings. It remembers your place, handles chapters and gives each person their own progress, which suits families and classrooms using LibriVox recordings.

If this is something you'd want in the catalog, I'm happy to open an issue and then a PR against `dev`.
