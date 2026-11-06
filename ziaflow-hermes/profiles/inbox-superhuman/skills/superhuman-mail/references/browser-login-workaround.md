# Browser-Based Superhuman Go Login Workaround

When the Superhuman Mail MCP server is not available in Hermes, use the browser to drive the Superhuman Go web app.

## Login Flow

- **Login page:** `https://id.superhuman.com/signin`
- **Email input:** `#email-input` (HTML `type="text"`, not `type="email"`)
- **Form:** `form._emailForm_dbuoj_74` — uses GET method to self (not a standard POST)
- **OAuth buttons:** Google, Microsoft, Apple (these open popups that get blocked by the browser tool)

## Pitfall: Form Submission Redirects to about:blank

The SPA's custom form handling causes the browser to navigate to `about:blank` when the email field is submitted via JavaScript event dispatch or CDP click. The form uses a GET request to self and the JS event system does not fire correctly through automation.

**Workaround:** After filling the email into `#email-input`, the page may show a "Continue with email" button. Clicking it can work if done via CDP with precise coordinates from `Accessibility.getFullAXTree` → `DOM.getBoxModel`, but it is unreliable. The `about:blank` redirect is a persistent issue.

## Pitfall: app.superhuman.com Is Blocked

The browser security layer blocks `app.superhuman.com` as a "private or internal address." Always use `id.superhuman.com/signin` for the login flow.

## Pitfall: OAuth Buttons Cause about:blank

Clicking Google/Microsoft/Apple buttons triggers OAuth popups that get blocked, leaving the main tab on `about:blank`. If you need OAuth, do it manually in a separate browser window and let the browser session pick up the session cookies afterward.

## Steps

1. Navigate to `https://id.superhuman.com/signin`
2. Wait for full render (the SPA uses Vite + module scripts)
3. Fill the email into `#email-input` via JS: `document.querySelector('#email-input').value = 'user@domain.com'`
4. Dispatch events: `input`, `change`, `blur` (React needs these)
5. If the flow transitions to password entry, the user may need to type the password manually (never accept passwords in chat)
6. Once logged in, navigate to `https://go.superhuman.com/` for the main app
7. Use browser interactions to draft emails, read threads, manage labels

## Known Limitations

- React SPA form events do not fire reliably via CDP
- The email input may be cleared by click events on surrounding buttons
- reCAPTCHA is present on the login page and must be solved manually
- No automation of the password entry step
