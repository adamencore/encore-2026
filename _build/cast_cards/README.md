# Cast cards (1080x1920 story size)

Template: the Peter Pan Jr. cast cards (Drive folder "Cast Cards - Peter Pan").
Headshot on top, presenter + show logo, COME SEE, first name, cast, dates,
venue, and a "get tickets @ ENCOREPA.ORG" bar.

`card.py` holds one THEME per show. Each card uses only that show's branding
(Adam, 2026-12-24): Little Mermaid = underwater art, cream logo, sea-glass
accents, "encore! presents"; Bright Lights = Aspire dot pattern, gold logo,
pink accents, "Aspire Performing Co. presents" (no encore wordmark).

`build_all.py` reads `people.json` (show, cast, first, last, file) and writes
one JPG per Young Artist. people.json and the headshots are NOT kept here:
this repo is public and must never hold photos of Young Artists. Build them in
the working folder (/home/claude/work/castcards) from the audition
registration sheets' headshot links, and deliver to Drive
"2027 Marketing Graphics/Cast Cards 2027 (Little Mermaid and Bright Lights)".

The Elfsight CDN is not reachable from the sandbox: the headshots were pulled
in the built-in browser, zipped there and passed through Drive.
