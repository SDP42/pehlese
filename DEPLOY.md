# Put PehleSe online

Live since 23 December 2026: pages at https://pehlese.vercel.app and server at https://pehlese.onrender.com. Every push to `main` updates both.

To set it up again from the start:

Both sites have free plans. Do Render first, because the Vercel pages need the server's address.

## 1. Render (the server)

1. Sign in at https://dashboard.render.com with GitHub. Allow access to the `pehlese` repository only.
2. Choose **New**, then **Blueprint**, and pick `SDP42/pehlese`. Render reads `render.yaml`, so there are no settings to type.
3. Check that the plan is **Free**, then apply it and wait for the status **Live**.
4. Open `https://pehlese.onrender.com`. The whole demo should already work here.

If Render gives the server a different address, put it in the first rewrite of `pehlese/vercel.json` and push.

## 2. Vercel (the pages)

1. Sign in at https://vercel.com with GitHub. Allow access to the `pehlese` repository only.
2. Choose **Add New**, then **Project**, and import `pehlese`.
3. Set **Root Directory** to `pehlese`. Leave everything else as it is, because `pehlese/vercel.json` holds the settings.
4. Choose **Deploy** and open the address that Vercel shows.

## 3. Check it

- The Family page opens and the cover gap shows a number.
- Digital twin shows 59% without PehleSe and 94% with it.
- Claim practice: record the voice note and invite Sunita. Her phone changes at once.
- "Use real phones" shows two QR codes that open on a phone.

The free server sleeps when nobody uses it. The first visit can take about a minute, so open the link shortly before a demo. A restart clears every visitor's progress.
