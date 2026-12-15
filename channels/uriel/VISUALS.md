# Future Uriel photo rendering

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