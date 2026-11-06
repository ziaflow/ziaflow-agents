# Implementation Plan - Fix Homepage Form Error

The homepage form is failing because it lacks the required `access_key` for Web3Forms. While the contact page has a hardcoded working key, the homepage form currently relies on an environment variable that is likely not set in the production or local environment.

## Proposed Changes

### [Component: Pages]

#### [MODIFY] [index.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/index.astro)

- Add the `accessKey` prop to the `ContactUs` component on the homepage, using the same key found on the functional `/contact` page.

```diff
         <ContactUs
           id="form"
+          accessKey="45824078-d31c-4031-9b48-404ac962a7a6"
           title="Start Your Digital Transformation"
```

## Verification Plan

### Manual Verification

- Navigate to the homepage.
- Fill out the contact form.
- Submit the form and verify that the "Thanks! We received your message." success message appears instead of the error.
- Verify through the browser console that no 400 errors are returned from `api.web3forms.com`.
