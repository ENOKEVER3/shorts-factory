# Pip & Pop — Channel 3

This profile is separate from MAKOKOGW and Uriel. No existing channel secrets are changed.

The manual **Pip & Pop - setup check (no upload)** action checks the Season 1 directory only. There is no scheduled publishing, render engine or active YouTube connection for this profile yet. The Shorts bank is deliberately empty: cartoon episodes must never become narrated photo slideshows through the Shorts pipeline.

Episodes use the separate `episodes.json` directory, five-minute targets, 1920×1080 at 24 fps and made-for-kids designation. Seasons 1–50 normally have 12 episodes; special seasons may have 15 or 22. Actual future episodes have not been created.

Before implementing uploads:
1. Finish storyboard/animatic, rigs, voices, music and actual OpenToonz animation; Blender is optional. Use free tools. Hosted AI tools may consume credits and are not assumed unlimited or free.
2. Review every asset's license and keep ownership, attribution and commercial-use records. AI artwork alone does not prove copyright clearance or trademark availability.
3. Approve the final episode and its audio/visual quality; store the approved export separately.
4. Authorize this channel independently using `PIPPOP_YT_CLIENT_ID`, `PIPPOP_YT_CLIENT_SECRET` and `PIPPOP_YT_REFRESH_TOKEN`. Never copy either existing channel's refresh token or paste tokens in chat.
5. Implement an approved-export uploader that checks channel identity before upload and on read-back, explicitly sets made-for-kids, prevents repeated episode codes, and stores state only after confirmed upload. The existing uploader hardcodes not-made-for-kids and MUST NOT be used unchanged.

Made-for-kids videos have restricted features, including comments and notifications; do not promise bell notifications or solicit comments. Search visibility, YouTube Kids inclusion and monetization are not guaranteed by keywords.