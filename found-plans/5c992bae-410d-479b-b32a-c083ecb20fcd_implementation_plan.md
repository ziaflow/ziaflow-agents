# Sanity Studio Setup

## Goal Description

Create the schema definitions for a new Sanity Studio instance located in `studio-gemini-blog`. This involves creating a TypeScript-based schema for blog posts and registering it.

## Proposed Changes

### Directory Structure

#### [NEW] studio-gemini-blog/schemaTypes/

- Create this directory if it does not exist (it currently does not).
- This assumes the user will complete the Sanity Studio initialization separately, or that this codebase is being prepared for it.

### Schema Definitions

#### [NEW] studio-gemini-blog/schemaTypes/postType.ts

- Create the `postType` schema definition using Sanity's `defineType` and `defineField`.
- Fields: `title` (string), `slug` (slug), `publishedAt` (datetime), `image` (image), `body` (block array).

#### [NEW] studio-gemini-blog/schemaTypes/index.ts

- Register `postType` in the `schemaTypes` array.

## Verification Plan

### Manual Verification

- Verify the files are created in the correct location.
- _Note:_ We cannot run the studio to verify functionality because the full studio environment (`package.json`, `sanity.config.ts`, etc.) is likely missing or incomplete due to the missing directory status.
