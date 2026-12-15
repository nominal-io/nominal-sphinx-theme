---
name: nominal-docs
description: Nominal's shared rules for writing docs and docstrings. Use when writing or editing any page in a docs site, a README, or a docstring in a Nominal repo.
---

# Nominal docs

- These are shared rules for all Nominal developer-facing docs.
- Each repo's `README.md` or `AGENTS.md` gives its folders, build commands, and layout. Read it too.
- Docs published on dev.nominal.io, the docs hub: read [hub.md](hub.md).
- Docstrings: read the file for the language.
  - Python: [python.md](python.md)
- Reviewing existing pages, alone or across a whole docs set: read [reviews.md](reviews.md).

## Contents

- [Structure](#structure)
  - [Guides](#guides)
  - [Examples](#examples)
  - [Reference](#reference)
- [Style](#style)
  - [General](#general)
  - [Accuracy and confidentiality](#accuracy-and-confidentiality)
  - [Audience](#audience)
  - [What to include](#what-to-include)
  - [Say the thing](#say-the-thing)
  - [Leads](#leads)
  - [Sentences](#sentences)
  - [Examples and code](#examples-and-code)
  - [Clear references](#clear-references)
  - [Lists and punctuation](#lists-and-punctuation)
  - [Links](#links)
  - [UI instructions](#ui-instructions)
  - [Terms](#terms)
  - [Files](#files)
  - [Visual](#visual)

## Structure

Most repos split docs into three types. Folders and names differ per project.

- Keep each page to one type.
- Link to another type rather than repeating it.

### Guides

- For: user doing a task with the product.
- Covers: how to get a task done, along the common path.
- Format: MyST Markdown pages

### Examples

- For: users looking for examples
- Covers: use-case driven examples that users can clone and modify or copy code from.
- Format: .py file, myst markdown, or Jupyter notebooks. Executable notebooks are preferred, as they are both user-friendly and testable.

### Reference

- For: a user looking up a specific class, function, field, or limit.
- Covers: a library from an API perspective. 
- Format: mostly generated from docstrings, layout controlled with myst markdown+sphinx. 

## Style

### General

- Explain things concisely and clearly.
- Use short sentences, with one idea in each.
- Use the active voice and the present tense. Address the reader as "you".
- Do not re-explain things that are explained in another doc. Link to it instead.
- When mixing narration with code, use comments to explain the code as much as possible. Inline if they fit, otherwise above the code block.

### Accuracy and confidentiality

- Public repos are public, including `%` comments. Never include customer information.
- Accuracy is the top priority. Accurate doesn't mean complete.
- Say only what a source backs. Check claims against code, changelogs, or an engineer.
- Frequency claims ("common", "usually") need evidence such as tickets, or stay out.
- Don't name private backend or frontend repos, the database, or other private stack details. Say "the underlying data store".
- Libraries a public client imports are public. Name them where the reader needs them, such as in imports.

### Audience

- The audience is developers and test engineers using Nominal, or likely future ones.
- They know their language and tools. Explain only what is specific to Nominal. Don't explain pass and fail, or what a plot is. Do introduce 
- Assume readers are new to Nominal. On advanced pages, link to introductory content.
- Describe the customer's application, not Nominal internals. A passed check means the check passed, not that the test plan did.
- Standard administrative tasks like hosting, settings, and single sign-on should clearly link directly to accomplishing those tasks.


### What to include

- Include a sentence only if the reader acts on it or needs it for the next step.
- Give the instruction, not the mechanism behind it.
- Exact rules and rare edge cases go in reference pages or error messages.
- Too much detail at once overwhelms. Leaving out common failure modes frustrates. Balance the two.
- Every error or limit a page documents tells the reader how to respond to the failure/limit.
- Say in a few words why a specific condition matters. For "on a zoomed-out chart", that's "because a zoomed-out chart averages points". If the reason wouldn't help readers, or no source gives one, cut the condition. Either way, the page gets no more complex.
- When information is needed but easy to understand from context, prefer context over complex sentence structures or parentheticals. For example, write "P1 down to P3", not "P1 to P3 (P1 is the highest)".
- Keep an option out of a page's main content if it doesn't work in most of the places readers would use it. Explaining what doesn't work would cost readers more time than the option saves them. If the option solves a specific problem, give it a short section of its own after the main content. Reference pages, such as a CLI command's, can still document it.
- Match page length to the task. No filler sections, recaps, or stacked caveats.
- Assume widely used standards. Write "ISO 8601", don't explain it.
- Nominal limitations that may change: show what works ("this example exports format X"), not the limit ("Nominal only supports X").
- Limits set by outside standards or protocols: state them plainly, with the workaround.
- Embed a small concept rather than make the reader switch pages.

### Say the thing

- Don't announce. Delete a sentence that only says the next one is worth reading ("Let's take a look:").
- Don't describe the page. Readers can see its structure.
- Don't sell. State what the code does, not how good it is: no "seamless", "powerful", "easy", "simply", or "just".
- Don't grade sources ("the client docs explain this well"). Link or quote them.
- Cut empty openers: "note that", "it is worth noting", "in fact", "of course", "interestingly", "importantly", "the key insight is".
- No rhetorical shape: no triples for rhythm, no one-line paragraph for effect, no metaphor where a plain name exists.
- To test a sentence, delete it and reread the paragraph. If nothing is lost, leave it out.
- Describe what exists, not what Nominal plans or does internally
- Where readers choose between two things, explain clearly which to use and why

### Leads

- The lead paragraph (`{.lead}`) or page opening says what the subject does and what it needs, in one or two sentences. It doesn't list the sections.
- Keep the lead simple. Tell readers why they'd read the page, not an abstract "you work with …".
- A lead can leave out exceptions. The subsequent paragraphs or a dedicated page section give the exact rule
- Leave permissions out of leads, and never state a tautology such as "editing a workbook needs edit permission on the workbook". Admin pages are the exception, because permissions are their subject.
- Not: "When a check fails, meaning its condition is met, it can create an event on the asset and send an alert to the tools your team watches, such as a Slack channel." It explains failing to test engineers, sounds wrong although it's accurate, and joins what a failure is with what happens after one.

### Sentences

- A sentence readers have to read twice needs rewriting, even if it's grammatical.
- One action that a user takes part in per clause. "An export job runs an SQL query in the background and writes the result to files you download when it finishes" chains two (run export job, download files). Write "An export job runs your query in the background. When it finishes, you download the result."
- Make the thing that acts the subject, with a literal verb. Write "If a hierarchy delimiter is set on your data source", not "If your data source gives a hierarchy delimiter".
- Say it the way readers think of it, even when another wording is accurate. "A check fails when its condition is met" is true in Nominal, but it sounds wrong.
- Keep the verb near its object. If a sentence runs on after its verb through several "that", "which", "with", or "for" phrases, split it.
- Don't chain purposes, as in "Build demos from data like your team's to show new users how your team works with it." Say what readers get: "Use a demo workbook to help new team members learn how your team uses Nominal."
- Cut danglers, phrases tacked on that readers don't need: "to find it by" at the end of a sentence, "as [page] shows" after a link [move the link somewhere else], or a gloss such as "meaning its condition is met". Headings can dangle too. "Bring data in" ends on a stray word.
- Use plain words. Some read as machine-written: data "lands in" a dataset (write "is stored in"), a condition "holds" ("is true"/"is met"), or "narrower" access ("only some people should see").

### Examples and code

- Lead each section with what the feature is for. Make the example show exactly that.
- Use values a reader would really use.
- Leave out filters, options, and placeholders the point doesn't need. Don't invent filters.
- To show syntax, use placeholders (`WHERE name = <channel name>`), not made-up literals.
- In code, write a date or time that doesn't matter as noon UTC on January 1 of the current year, such as `2026-01-01T12:00:00Z`, so readers can tell it's arbitrary. Sample output can keep the values a real query returned.
- Examples under about 30 lines follow these rules strictly. Full applications can relax them.

### Clear references

- Every "this", "that", and "it" must be clear to the reader. If readers could ask "what is it?", name the thing. In "a workbook on it", "it" could be the data, the asset, or the run.
- Referring back to an earlier section is fine ("the tags section above").
- Referring back to a specific item far away is not ("the query two pages up").
- "Also counts" and similar work only in the same sentence as the thing they point to.
- "Instead", "otherwise", and similar need what they contrast with in the same section. Don't open a section with "Instead", because readers arrive from the heading with nothing to contrast.
- Better: explain it with the original item, unless that makes it too dense.

### Lists and punctuation

- Explain in prose. Open sections with sentences, not a list.
- Numbered lists for steps.
- Bullets only for short, parallel items a reader scans.
- Separate facts looked up on their own stay a list, one point per item.
- Items that depend on each other, or form one explanation, become prose.
- A long item is a reason to trim it, not to drop the list.
- Use semicolons rarely. Use one only when it reads faster than two sentences.
- Reread each sentence with three or more commas that isn't a plain list. If it has more than one idea, split it while retaining the connection between the ideas.
- Don't join two statements with a colon, as in "The result is the first point: the value when the condition first holds." Write one sentence, or two. A colon before a list, an example, or code is fine. In technical documents, avoid colons that only serve as a presentation flourish.
- Limit parenthetical statements to simple clarifications or details (like this one). If more than a few words (for example, like this, explaining the purpose of a specific setting being applied), split into its own sentence.
- Use the Oxford comma in a list of three or more items: "assets, runs, and workbooks".

### Links

- Link wherever it helps, even if the page already links there.
- Don't link the same place in every paragraph.
- Put the link on the action. Write "If your team already has an extractor image, [upload and register it](register.md)", not "upload it, as [Register an image](register.md) shows." When the linked page is about the action you just named, don't add an "as [page] describes" ending.

### UI instructions

- Write UI labels exactly as on screen, checked against the source. For example, **CONFIRM & INGEST**.
- Quote error messages exactly as the product shows them, checked against the source. Don't document a message the code doesn't produce.
- Name screen elements by their on-screen labels, not code names.
- No label? Use the common term: "sidebar", not "rail".

### Terms

- Use one term for one concept, every time. Don't swap in a synonym to make a paragraph read better.
- Use the names Nominal uses: asset, dataset, channel, workbook, profile. Where this is ambiguous (physical asset vs nominal asset) use a qualifier like "nominal asset" or "metadata asset" consistently. Only use this qualifier when it is actually ambiguous.
- "REST API" or "gRPC API", never bare "API". The SDKs are APIs too.
- UI labels keep their own wording: "API key", the **API keys** page.
- Graphical interface: "user interface" or "UI". Command line: "CLI", "command line interface", or "terminal interface".
- Product: "Nominal" or "the Nominal platform", not "Nominal Core".
- "Nominal for Developers" is only the client-access product without the UI. Use "Nominal" for anything the whole platform does.
- Don't use "load bearing" unless the topic is physical loads.
- "Real-time" only for deterministic control, with guaranteed timing. For data shown with low latency but no guaranteed timing, say "live".

### Tables

- Right-align columns of quantities, such as counts, measurements, and durations, with `---:` in the separator row.
- Left-align text, and numbers that are labels, such as IDs, years, and versions.
- In a right-aligned column, give each value the same number of decimal places.

### Files

- No draft status in files, including comments ("pending rewrite").
- Some markers are intentional, such as `% SCREENSHOT:`. Ask before removing one.
- Provenance comments (`% Source: <commit>, <path>`) are fine if they don't name private repos.

### Visual

- Don't lower text contrast.
- Click targets are at least about 16 px square.
- Check diagrams as rendered. Rework one that is much taller than it is wide, for example by changing its direction.

