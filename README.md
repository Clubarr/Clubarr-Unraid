<p align="center"><img src="clubarr-icon.png" width="112" alt="Clubarr logo"></p>

# Clubarr for Unraid

This is the Unraid Community Applications template for **[Clubarr](https://github.com/Clubarr/Clubarr)**. Clubarr provides invitations, accounts and a member page for self-hosted Plex, Jellyfin, Emby and Silo communities.

This repository carries **only the stable production release**: `ghcr.io/clubarr/clubarr:latest`. `:latest` and `:stable` always point to the same verified release. Beta and dev images are not listed in Community Applications.

## Install

1. In Unraid, open **Apps** (Community Applications) and search for **Clubarr**.
2. Check the settings:
   - **Web UI:** port `8080`.
   - **Config:** `/mnt/user/appdata/clubarr`. It holds the database, the encryption key and the setup token. Back it up.
   - **APP_URL:** the address people open Clubarr on, for example `https://club.example.com`. Clubarr uses it in mails and invitation links.
   - **Advanced:** set `TRUSTED_PROXIES` (the IP or network of SWAG, Nginx Proxy Manager or Traefik) and `SESSION_SECURE_COOKIE=true` when Clubarr is reached over https only.
3. Click **Apply**. When the container has started, open its log and copy the **setup token**.
4. Open the Web UI, enter the token and create the first administrator.

Clubarr uses SQLite by default; PostgreSQL and MariaDB are optional. See the [configuration guide](https://github.com/Clubarr/Clubarr/blob/main/docs/configuration.md).

## Update and back up

- **Update:** in the Docker tab, choose *Check for updates*, then *Apply update*. SQLite installations get a backup before migrations run.
- **Back up:** stop the container, then copy `/mnt/user/appdata/clubarr`. Never lose the encryption key in it.
- **Roll back:** pin a version tag such as `ghcr.io/clubarr/clubarr:1.0.0` and restore the matching backup ([rollback](https://github.com/Clubarr/Clubarr/blob/main/docs/configuration.md#rollback)).

Existing installations keep their own container name, config directory, database and encryption key.

## Support

GitHub is Clubarr's only official support platform; there is no separate Unraid forum thread or Discord.

- **Bugs and feature requests:** [Clubarr issues](https://github.com/Clubarr/Clubarr/issues/new/choose). Include the Clubarr version and the container log, with secrets removed.
- **Questions and setup help:** [GitHub Discussions](https://github.com/Clubarr/Clubarr/discussions).
- Security reports: see [SECURITY.md](https://github.com/Clubarr/Clubarr/blob/main/SECURITY.md).

## Maintainers

`unraid/clubarr.xml` in [Clubarr/Clubarr](https://github.com/Clubarr/Clubarr) is the source of truth. To change the template:

1. Change it there first, through a PR.
2. After the next stable release, copy it here unchanged.

CI validates the XML and the Community Applications rules (stable image only, https links, one template). It also fails, daily too, whenever `clubarr.xml` differs from the copy in the newest stable release of Clubarr/Clubarr.

## License

[AGPL-3.0-or-later](LICENSE), the same as Clubarr.
