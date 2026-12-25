# Audiobookshelf for Project N.O.M.A.D.

Run [Audiobookshelf](https://github.com/advplyr/audiobookshelf), a self-hosted audiobook and podcast server, as a custom app on [Project N.O.M.A.D.](https://github.com/Crosstalk-Solutions/project-nomad) You get the settings, an optional install script, and notes on using it offline.

This is an unofficial community project. It is not affiliated with, endorsed by or supported by Project N.O.M.A.D. or Audiobookshelf.

## Tested versions

| Software | Version |
| --- | --- |
| Project N.O.M.A.D. | 1.36.1 on Ubuntu 26.04, x86-64 |
| Audiobookshelf | 3.0.1 (`ghcr.io/advplyr/audiobookshelf:3.0.1`) |

The image is also published for 64-bit ARM, which has not been tested here. Audiobookshelf 3.0 was a major release with a new web client, and it came out in December 2026.

With one short book in the library, the app used about 75 MB of memory idle and peaked at 155 MB while merging a file to m4b. A large library will need more. The image takes about 650 MB of disk.

## Install from the Supply Depot

1. Open NOMAD in your browser and go to the **Supply Depot**.
2. Click **Add Custom App**.
3. Fill in the form with the values below. Click **Add Volume** once for each volume.
4. Click **Install** and wait for the Audiobookshelf card to show **Running**. The first install downloads the image, so this step needs internet.

| Field | Value |
| --- | --- |
| Docker Image | `ghcr.io/advplyr/audiobookshelf:3.0.1` |
| Display Name | `Audiobookshelf` |
| Category | Media |
| Icon | Book |
| Port Mappings: container port | `80` |
| Port Mappings: host port | `8600` |
| Environment Variables | none |
| Memory (MB) | `1024` |
| CPUs | `1` |

| Volume host path | Container path | Holds |
| --- | --- | --- |
| `/opt/project-nomad/storage/audiobookshelf/config` | `/config` | Database: accounts, libraries, progress |
| `/opt/project-nomad/storage/audiobookshelf/metadata` | `/metadata` | Covers, cache, logs, backups |
| `/opt/project-nomad/storage/media/Audiobooks` | `/audiobooks` | Your audiobooks |
| `/opt/project-nomad/storage/media/Podcasts` | `/podcasts` | Your podcasts |

Docker creates any of these folders that don't exist yet. If NOMAD's storage is somewhere other than `/opt/project-nomad/storage`, change the start of each host path to match.

NOMAD fills in the host port for you, starting at 8600. If you already have a custom app on 8600, keep the port NOMAD suggests and use it wherever this page says 8600.

The form should show no warnings. If it does, read them before you tick the **install anyway** box.

## Install with the script

The script makes the same request as the form, through NOMAD's own API. It needs Python 3 and nothing else, and it can run on any computer that can reach your NOMAD.

```bash
git clone https://github.com/jaycollett/nomad-audiobookshelf.git
cd nomad-audiobookshelf
python3 install.py http://YOUR-NOMAD
```

| Option | What it does |
| --- | --- |
| `--port 8610` | Uses a different host port |
| `--storage /path/to/storage` | Sets the storage folder if yours is not the default |
| `--dry-run` | Runs the checks without installing |

If the port is taken, the script stops. If Audiobookshelf is already installed, it changes nothing and lists any settings that differ. It has no code to delete apps or files.

The settings are in [app.json](app.json), in the format NOMAD's `POST /api/system/services/custom` endpoint accepts.

## First-time setup

1. Click **Open** on the Audiobookshelf card, or go to `http://YOUR-NOMAD:8600`.
2. Create the root user. This account controls the server, so give it a real password. Do this soon after installing, because until then anyone on your network can claim it.
3. Sign in, then click **Add your first library**.
4. Choose **Books** as the media type and name the library. Under **Folders**, type `/audiobooks` and press Enter, then click **Create**.
5. Click **Scan**. Audiobookshelf doesn't scan a new library by itself.

For podcasts, add a second library with the **Podcasts** media type and the folder `/podcasts`.

## Adding books

There are three ways to get books in:

- Click **Upload** in Audiobookshelf and drop in files or folders.
- If you have NOMAD's File Browser app, upload to `media/Audiobooks`.
- Copy files to `/opt/project-nomad/storage/media/Audiobooks` on the NOMAD machine. The folder belongs to root, so you'll need `sudo`.

Once the library exists, new files are picked up without another scan.

Give each book its own folder. A layout of `Author/Book Title/` lets Audiobookshelf read the author and title from the folder names:

```text
Audiobooks/
  Abraham Lincoln/
    Gettysburg Address/
      gettysburg.mp3
```

The [directory structure guide](https://audiobookshelf.org/docs/documentation/libraries/book-library/directory-structure) covers series, narrators and multi-part books. [LibriVox](https://librivox.org) has free public-domain recordings if you want something to start with.

If you also run NOMAD's Jellyfin app, both apps use the `media` folder. Point each Jellyfin library at its own subfolder and they won't get in each other's way.

## Mobile apps

Audiobookshelf's own apps are in beta. The [Android app](https://play.google.com/store/apps/details?id=com.audiobookshelf.app) is on Google Play. The iOS app is on TestFlight, and its project page says the beta is full. The Audiobookshelf site also lists [community apps](https://audiobookshelf.org/docs/documentation/community/community-apps).

Enter `http://YOUR-NOMAD:8600` as the server address. The phone has to be on the same network as your NOMAD. The apps can download books to the phone for listening away from it.

Install the app and sign in while you still have internet, since app stores won't work offline. The mobile apps were not tested as part of this project.

## What works offline

Everything in the left column was tested in a container with no network access.

| Works offline | Needs internet |
| --- | --- |
| Starting the server, including a first start | Downloading or updating the image |
| Signing in and browsing | Matching books to online details and covers |
| Streaming and seeking | Finding, subscribing to and downloading podcasts |
| Saving progress | Audiobookshelf's check for a new release |
| Scanning in new books | Getting the mobile app |

Online book searches fail without breaking anything, but they are slow to give up: 20 to 35 seconds in testing. Leave **Auto Fetch Metadata** off when uploading offline. Books take their details from their own tags and folder names, so tagging files beforehand helps.

When you do have internet, the web client asks GitHub for the list of Audiobookshelf releases.

## Updating

1. Make a [backup](#backup).
2. Read the [Audiobookshelf release notes](https://github.com/advplyr/audiobookshelf/releases).
3. In the Supply Depot, choose **Manage > Edit** on the card.
4. Change the version at the end of the image name and click **Save & Recreate**.

NOMAD restores the old container if the new one doesn't stay running. That doesn't undo changes a new version has made to the database, which is why the backup comes first.

**Update (pull latest)** downloads the same version again, because the image name includes a fixed version. NOMAD 1.36.1 doesn't show available updates for this app.

## Backup

In Audiobookshelf, go to **Settings > Backups** and click **Create Backup**. Automatic backups are off until you turn them on there. These backups hold accounts, progress and library details. They don't include your audio files, and they are stored on the same disk, so download a copy.

For a full backup, choose **Manage > Stop** in the Supply Depot, copy these folders to another disk, then start the app again:

```text
/opt/project-nomad/storage/audiobookshelf
/opt/project-nomad/storage/media/Audiobooks
/opt/project-nomad/storage/media/Podcasts
```

## Uninstall

Choose **Manage > Delete** in the Supply Depot. This removes the container and leaves your files alone, so installing again with the same settings brings everything back. Tick the box in the dialog to remove the image too.

To erase the accounts, progress and settings as well, delete `/opt/project-nomad/storage/audiobookshelf` yourself. Your books are in `/opt/project-nomad/storage/media`, which other NOMAD apps may also use.

## Troubleshooting

**The library is empty.** Click **Scan**. If it's still empty, check that the library folder is `/audiobooks`, which is the path inside the container, and not the `/opt/project-nomad/...` path.

**The page doesn't open.** Give it a few seconds after installing, then check **Manage > Logs**. A working server logs `Listening on port :80`. That is the container's port, and you still connect on 8600.

**The card disappears after you click Install.** NOMAD removes a custom app when its install fails. A common cause is a port held by something outside Docker, which NOMAD's form can't see. Try another port.

**NOMAD says the app already exists.** Only one custom app can use a given display name. Delete the old one, or edit it.

**You want a fresh start.** **Manage > Force Reinstall** warns that it deletes all app data. In NOMAD 1.36.1 it left this app's data in place, because the data is in ordinary folders and not in Docker volumes. To reset the app, follow the uninstall steps, delete the `audiobookshelf` folder and install again. Don't count on Force Reinstall being harmless in other versions.

## Getting it into the official catalog

The [proposal](proposal) folder has a draft catalog entry and a draft roadmap post. Neither has been accepted by Project N.O.M.A.D.

## License

The files in this repository are under the [MIT License](LICENSE). Audiobookshelf is a separate project under the [GPL-3.0](https://github.com/advplyr/audiobookshelf/blob/master/LICENSE). No Audiobookshelf code is included here; NOMAD downloads the image from its publisher.
