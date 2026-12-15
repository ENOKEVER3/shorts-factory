# Future Uriel photo rendering

## Moving stock footage (video-first, review-required)

Uriel now prefers a reviewed stock MP4 for the exact narration sentence over a
still photo. Unavailable or unreviewed clips retain the existing subject-matched
photo path; missing subject photos still hold a render. No scheduled search,
paid provider, AI illustration or unrelated-video substitution is introduced.
MAKOKOGW, Pip & Pop, existing ready videos and posting windows are unchanged.

Shortlist one scene explicitly, using the existing free provider keys:

On GitHub, open **Actions → Uriel - free stock footage drafts → Run workflow**.
Choose the story ID and sentence number; the output artifact contains candidate
clips and an unapproved review record. This separate manual workflow has no
YouTube credentials, no schedules and no publishing permission. It does not
alter queues or posted history. A successful search may return zero candidates;
that is not a finished or reviewed scene.

Or run locally:

```bash
python -m channels.uriel.stock_video --script u-043 --scene 2 --out out/u-043-scene-02
```

This searches only one concrete subject on Pexels/Pixabay, caches responses for
24 hours, downloads at most two candidates per provider (40 MB each), and writes
an **unapproved** `review.json`. It only accepts portrait live-action footage
with matching subject metadata. A search rank or matching tags cannot prove that
a clip explains a mechanism; watch the entire candidate against the sentence.

Review the source page, current licence, creator and usage context. Stock is
copyrighted but licensed for permitted free uses, not public-domain evidence.
Never portray an identifiable stock person as the criminal, suspect or victim
in a real case. Avoid logos/endorsement implications; a disclaimer does not
override a licence restriction. Only after these checks, fill `reviewed_by`
and set `subject_matches`, `commercial_use_checked`, `people_context_checked`
and `approved` to true for the selected clip. Keep rejected records false.
Copy the chosen file and combined review records into
`content/stock-video/<script_id>/`. Review binds to the exact sentence, local
file SHA-256, provider page and licence URL. Changed narration or footage requires
fresh review. No command auto-approves footage.

Render uses edge-to-edge 9:16 cover crop, trimmed at sentence boundaries. Short
clips loop to fill their sentence, never freeze the last frame. Stock audio is
not mixed; the existing narrator, captions and backing remain. Credits link to
the creator/source and licence and explicitly say illustrative, not case evidence.
This is moving documentary B-roll, not custom 3D anatomy/character animation.

Default published API limits: Pexels 200 requests/hour and 20,000/month;
Pixabay 100/minute with 24-hour caching and no systematic mass downloads.
Actual account quotas must be checked separately; this tool does not claim
unlimited access. Missing keys/rate limits do not trigger retries or paid calls.
Pexels currently reports paused new key issuance; an existing Pixabay key is
already configured on GitHub. No provider key is exposed in review records.

New renders fill the 1080 × 1920 frame with an EXIF-correct centre crop, rather
than displaying a smaller photograph over a blurred copy. Portrait search is
preferred. Centre cropping may remove landscape edges; photos remain stills
with restrained motion, not moving footage or reconstructed crime scenes.

Legacy scripts that cycle three generic queries are resolved using concrete
subjects in each sentence. Existing more detailed scene plans stay intact.
Fingerprint stories keep ridge/evidence scenes on fingerprints and database
scenes on computers. A database's millions of records never select banknotes;
money queries require financial words. Generic investigations select police,
not the poorly indexed compound query "court records". Provider subject
matching remains strict; these corrections are not permission to show unrelated photos.
Pexels descriptions, Unsplash descriptions/tags and Pixabay tags must contain
the selected query's subject terms. Missing descriptions or unrelated results
are rejected. These checks improve relevance but are not visual-semantic proof
or proof that a photo depicts the actual historical event.

Facial-recognition stories show faces, computers, police and crowds per
sentence. When the precise query finds nothing, the search tries a short list
of broader words for the same subject (`alternates`, for example portrait ->
face); every alternate passes the same strict label check.

If a sentence lacks a matching real image, the render is held with the missing
scene numbers; it must not borrow an unrelated neighbouring image. Supply a
reviewed sentence-specific image under `content/scenes/<script_id>/scene_XX.*`
or revise that scene's query before retrying. All providers remain free, and
there is no AI-generation fallback for Uriel.

Previously published or already-rendered queued videos do not change when
source code changes. They require a separate intentional re-render; this change
does not delete queue entries, re-upload videos, edit credentials or schedules,
or alter MAKOKOGW/Pip & Pop rendering behaviour.