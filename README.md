# NJCQ AltStore Source

AltStore / SideStore / SideInstaller source with two apps, stable releases only:

- **SakuraMedia** — iOS client for a self-hosted SakuraMedia backend
  (upstream: [tinypinglite/sakuramedia](https://github.com/tinypinglite/sakuramedia))
- **GestaltX** — MobileGestalt editor for iOS
  (upstream: [huami1314/GestaltX](https://github.com/huami1314/GestaltX))

## Subscribe

Add this source URL in your AltStore-compatible app:

```
https://raw.githubusercontent.com/nj106/altstore-source/main/source.json
```

## Updates

A GitHub Actions workflow runs daily at 02:47 UTC (and on manual dispatch),
checks both upstreams for the latest stable (non-prerelease) release with an
`.ipa` asset, and commits an updated `source.json` when something changed.
Each app is updated independently — one upstream failing does not block the
other.
