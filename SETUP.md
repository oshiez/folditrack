# Setting up FoldiTrack

Do step 1 to get the app out. Steps 2 to 4 are optional and can come later, in any order.
An adult should own the accounts in steps 3 and 4.

## 1. Put it online (GitHub Pages, free)
1. Push this folder to a public GitHub repository called `folditrack`.
2. In the repository: Settings > Pages > "Deploy from a branch" > branch `main`, folder `/docs`.
3. The website is `https://YOUR-NAME.github.io/folditrack/` and the app is at `/app/` on it.

Want your own address, like folditrack.app? Set it up before people start using the app. What they save belongs to the address they opened it at.

## 2. Feedback to your email (Web3Forms, free)
1. Make an email just for the app.
2. At web3forms.com, enter it to get an access key.
3. In `site.json`, fill in `operator` (the name of the person responsible), `contact` (that email) and `feedbackKey`.
4. Run `python3 build.py` and push.

The key only lets people send you messages. Your address isn't in it. `contact` does show in the privacy policy, so use the app's email there, never a personal one.

## 3. Login and syncing (Supabase)
1. Make a project at supabase.com. Pick a region close to most of the people using it.
2. SQL Editor > New query: paste all of `accounts.sql` and press Run.
3. Authentication > URL Configuration: set Site URL to the app's address ending in `/app/`, and add the same address to Redirect URLs.
4. Authentication > Sign In / Providers > Email: keep "Confirm email" on and set the shortest password to 8.
5. Authentication > Emails > SMTP Settings: connect an email service. **Without this, only people on your Supabase team get the emails**, so nobody else can sign up.
6. In `site.json`, fill in `operator`, `contact`, `place` (your state or country), `accountsUrl` (the project URL) and `accountsKey` (the **publishable** or **anon** key, never the secret one).
7. Run `python3 build.py`, push, then make an account on your computer and log in on your phone.

Good to know:
- Free projects pause after about a week with little use. The app keeps working on each device, but logging in and syncing stop until you press Restore in Supabase.
- The terms and privacy policy change by themselves to match what's switched on. Have an adult read them before launch. They're careful drafts, not legal advice.
- If there's ever a leak, tell people quickly. Many places require it.

## 4. Microsoft Store (free to join)
1. An adult signs up at storedeveloper.microsoft.com. Microsoft checks a photo ID.
2. In Partner Center, reserve the name FoldiTrack. Copy the three values under Product identity.
3. At pwabuilder.com, enter the app's address (ending in `/app/`), choose Windows and paste those values. It gives you a package.
4. Upload it in Partner Center with the text and pictures from `store-listing`.

## Updating the app
1. Change `app.html`.
2. Run `python3 build.py`.
3. Push. Open apps show an Update button, and the others update the next time they're reopened.
