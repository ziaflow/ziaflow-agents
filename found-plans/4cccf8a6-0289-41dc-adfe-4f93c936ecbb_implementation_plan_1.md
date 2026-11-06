# ZiaFlow Clarity Pack: Implementation Plan

By splitting the packs apart, we completely avoid the Coda multi-domain penalty and can publish the packs immediately without awaiting support approval. We will begin by building the **Microsoft Clarity** standalone Pack.

## Proposed Changes

We will create a new Coda pack specifically for Microsoft Clarity.

### `ZiaFlowClarity/pack.ts`
We will build the Microsoft Clarity sync table natively.

#### [NEW] [pack.ts](file:///c:/Users/jerem/packs-sdk-fork/ZiaFlowClarity/pack.ts)
- **Network Domain**: Restrict purely to `clarity.ms`.
- **Authentication**: Instead of passing the token as a formula parameter (as we did previously), we will upgrade this to a professional `coda.AuthenticationType.CustomHeaderToken` or `coda.AuthenticationType.HeaderBearerToken`. This way, you authenticate the Pack once in the Coda UI, and it securely stores your Clarity token, automatically injecting it into the `fetcher` headers!
- **Sync Table (`ClarityDaily`)**: Fetch from the `/v1/raw/export/project/{projectId}/project-live-insights` endpoint. The `projectId` can be provided as a sync parameter since you might monitor multiple projects.

## User Review Required

> [!NOTE]  
> Please review this new architecture. By moving authorization to the Pack Level (instead of parameter-level), the Coda experience handles token security natively. Do you approve moving forward with implementing the `ZiaFlowClarity` pack?

## Verification Plan

### Automated Tests
- Run `npx coda validate pack.ts` on `ZiaFlowClarity/pack.ts`.
- Run `npx coda create` and `npx coda upload` to successfully push the standalone pack configuration to Coda.
