# Reviewing docs

The rules in [SKILL.md](SKILL.md) apply sentence by sentence, as you write. A review reads pages that already exist. Some problems only show across a page or a whole section, such as a term that no page explains, a condition with no reason, or a lead that makes sense only after reading the rest.

## Before you change anything

- Fix what is wrong or breaks a rule, and leave the rest. A missing Oxford comma is a reason to add a comma, not to rewrite the sentence.
- A person may have reworded a sentence on purpose. Before changing wording, read the page's recent history with `git log -p -- <page>`. Never put back wording, content, or markers such as "pre-release" that a person removed.
- A fix never makes the page more complex. If explaining something takes more words than it is worth, cut the claim instead.
- An unclear term or claim is a question to research, not a finding to hand back. Check the code, changelogs, and other pages, and resolve it. If no source settles it, say what you checked.
- Some calls belong to the person who asked for the review, such as whether detail is more than readers need. List them, and let that person decide each one.
- Report findings in the order they appear on the page, with the file and line of each.

## Reviews to run

Each review looks for one kind of problem across a set of pages.

### Rules

Read each page against SKILL.md and fix only the violations.

### New reader

This review checks that each section of the docs makes sense on its own to someone new to Nominal.

1. Read the section's index page, then each page in it, one at a time, as if it were the only page you'd read.
2. Assume the reader has Nominal open and knows what it's for. They also know their own field, such as what a plot is or what pass and fail mean. Don't assume they know Nominal's own terms, such as what it means for a check to recover.
3. List each term or idea the page uses but doesn't explain.
4. For each one, look for an explanation in this order: other pages in the same section, the glossary, then the concept pages, and finally the rest of the site. If one explains it, link to it. If none does, revise the page so it explains it.
5. If a gap needs more than the section to resolve, research it across the whole docs set and the product's code, then decide how to present it. If the content does not exist, add an explanation. If it does, link to it. If the explanation is small and the source page which explains it is "far" (eg, linking to an entirely different section to explain what "recovery" means) and the definition is unlikely to change simply re-explain the concept locally. It is better to duplicate small pieces of content than to force the user to context-switch.

### Reasons

This review finds specific conditions that come without a reason, such as "only for windows of 10 minutes or shorter". Readers who don't know why a condition applies can't tell when it matters to them.

1. Find each condition, limit, or qualifier whose reason the page doesn't give.
2. Trace it in the code to find the reason.
3. If the reason helps readers, add it in the fewest words. If it doesn't help them, cut the condition. If it's wrong, correct it.
4. If no source gives a reason, leave the text as it is and list it for an engineer.

### Leads

Read only the leads in a section, one after another, as a reader asking "what is this, and why would I read the rest of this page?" Rewrite any lead that makes them read it twice, using the Leads and Sentences rules in SKILL.md.

### Sentence patterns

Some of SKILL.md's sentence and punctuation rules name patterns you can search for. Find each of these, then read each match in its paragraph:

- sentences with three or more commas, or two in text you just wrote
- colons that join two statements
- danglers, such as "as [page] shows"
- words that read as machine-written, such as "lands"
- "Instead" or "Also" opening the first paragraph under a heading

Many comma matches are plain lists, which stay as they are.

### Claims against the product

- Every error message a page quotes exists in the code, word for word.
- Every capability a guide offers works where readers would use it. One that works only in some places comes out of guides.
- UI labels match the source.

### Rendered pages

Build the docs and look at the pages. Check that images and their captions show, and that no diagram is much taller than it is wide.

## Reviewing many pages with agents

A review of a whole docs set is too much for one agent's context, so split the review using appropriately sized agents (don't use fable to check for commas).

1. Split the pages by sidebar section, with one agent per section, and give each agent one review to run.
2. Have the agents report the changes they propose, not edit files.
3. Check each proposal against the source and the rules before you apply it. A reviewing agent can put back text a person removed, or turn a missing comma into a rewrite.
4. Resolve what the agents couldn't, using the whole docs set and the code. Don't pass "unknown" back to the person.
5. Apply the changes and build the docs. Then give the person a short overview of the kinds of fixes you made, with links to any that may be more than readers need.
