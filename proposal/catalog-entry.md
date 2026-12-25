# Proposed Supply Depot entry

This is a proposal. It has not been submitted to or accepted by Project N.O.M.A.D. It follows the style of the upstream `dev` branch as of December 2026.

The same image, container port, folders and a 1 GB memory cap were tested as a custom app on NOMAD 1.36.1. The code below has not been built or run inside NOMAD.

## `admin/constants/service_names.ts`

```ts
  AUDIOBOOKSHELF: 'nomad_audiobookshelf',
```

## `admin/database/seeders/service_seeder.ts`

```ts
    {
      service_name: SERVICE_NAMES.AUDIOBOOKSHELF,
      friendly_name: 'Audiobookshelf',
      powered_by: 'Audiobookshelf',
      display_order: 29,
      description: 'Audiobook and podcast server that keeps your place across devices',
      icon: 'IconBook',
      container_image: 'ghcr.io/advplyr/audiobookshelf:3.0.1',
      source_repo: 'https://github.com/advplyr/audiobookshelf',
      container_command: null,
      container_config: JSON.stringify({
        HostConfig: {
          RestartPolicy: { Name: 'unless-stopped' },
          PortBindings: { '80/tcp': [{ HostPort: '8510' }] },
          Binds: [
            `${ServiceSeeder.NOMAD_STORAGE_ABS_PATH}/audiobookshelf/config:/config`,
            `${ServiceSeeder.NOMAD_STORAGE_ABS_PATH}/audiobookshelf/metadata:/metadata`,
            `${ServiceSeeder.NOMAD_STORAGE_ABS_PATH}/media/Audiobooks:/audiobooks`,
            `${ServiceSeeder.NOMAD_STORAGE_ABS_PATH}/media/Podcasts:/podcasts`,
          ],
        },
        ExposedPorts: { '80/tcp': {} },
      }),
      ui_location: '8510',
      installed: false,
      installation_status: 'idle',
      is_dependency_service: false,
      is_custom: false,
      category: 'media',
      depends_on: null,
      metadata: JSON.stringify({ minMemoryMB: 512, minDiskMB: 5120 }),
    },
```

## `admin/constants/supply_depot_docs.ts`

This adds the **Docs** item to the app's Manage menu.

```ts
  [SERVICE_NAMES.AUDIOBOOKSHELF]: 'audiobookshelf',
```

## `admin/docs/supply-depot-apps.md`

```markdown
## Audiobookshelf {% #audiobookshelf %}

A server for your audiobooks and podcasts. Listen in a web browser or the Audiobookshelf mobile apps, and it keeps your place across devices. Each person can have their own account and their own progress.

**Official site:** [audiobookshelf.org](https://audiobookshelf.org) · **Source:** [github.com/advplyr/audiobookshelf](https://github.com/advplyr/audiobookshelf)

**First time you open it:**

1. Create the root user. This is the main account that controls the server, so give it a real password and keep track of it.
2. Sign in and click **Add your first library**.
3. Choose **Books**, name the library, type `/audiobooks` under **Folders** and press Enter, then click **Create**.
4. Click **Scan**. A new library isn't scanned until you do.

For podcasts, add a second library with the **Podcasts** type and the folder `/podcasts`.

**Adding books:** Use the **Upload** button, or put files in `media/Audiobooks` with File Browser. Give each book its own folder, for example `Author/Book Title/`. New books show up without another scan.

**Your data:** Audiobooks live in `storage/media/Audiobooks` and podcasts in `storage/media/Podcasts`. Accounts, progress, covers and backups live in `storage/audiobookshelf`.

**Works offline:** Listening, saving progress and adding your own books all work offline. Looking up book details and covers, and finding or downloading podcasts, need the internet. An online lookup can take around 30 seconds to give up when you're offline.
```

## Notes for reviewers

- **Port:** every multiple of ten from 8400 to 8490 is taken in the current catalog, and MeshCore Web uses 8500. 8510 is the next free one.
- **Pre-install step:** none needed. The container runs as root and Docker creates the four folders.
- **Folders:** books and podcasts go under `media` so File Browser can reach them. The names don't clash with the folders created for Jellyfin (`Movies`, `TV Shows`, `Music`, `Photos`).
- **Health check:** the image doesn't define one. `GET /healthcheck` returns 200 if one is wanted, though the Audiobookshelf docs advise against polling it.
- **Port audit:** `admin/scripts/audit_catalog_ports.py` reads the catalog from the database, so it covers this entry without changes. It has not been run with it.
- **Icon:** `IconBook` is already in the icon map. Calibre-Web uses it too, so a headphones icon may be a better choice.
- **Resource figures:** the 512 MB and 5 GB minimums are estimates, matching Calibre-Web. Measured use with one short book was 75 MB idle and 155 MB at peak.
