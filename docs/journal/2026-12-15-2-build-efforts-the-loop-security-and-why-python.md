# 2026-12-15 (2): build efforts, the loop, security, and why Python is enough

Ryan read the scaffolding, before any commit, and raised four things.

1. **"Will this be ok to host on GitHub Pages?"** Yes. The research sites are static,
   non-commercial and small, well inside Pages' limits (1 GB per site, a soft 100 GB of traffic a
   month). The one catch: Pages on a free account needs a public repo, and topic repos are meant
   to be public. Added to ADR-0004's consequences. That ADR is still in its first review and has
   never been committed.
2. **A second kind of research.** *"i want to build an automated drone to survey my property"*
   needs research *and* implementation decisions. Its best sources are regulations, standards and
   official documentation, not just peer-reviewed papers, and it carries sector concerns. This
   became ADR-0012: evidence and build efforts, each with its own source tiers. Build efforts add
   sector, decision and security pages.
3. **Going back and forth between defining and researching**, for every kind of effort. This
   became ADR-0013: the definition is a living page, each change cites its cause, and anything
   that rested on it is marked to re-check.
4. **Why deviate from the provable standard?** Ryan's own framing: the public output is what has
   to be super reliable, and the tools have to be reliable and efficient. This became ADR-0011:
   - a rung-by-rung comparison: Python at provable-lite stands where TypeScript does, and neither
     reaches Rust;
   - the decision: the highest bar applies to the published site, and the build checks its
     invariants (citations resolve, source pages are complete, DOIs are live, retractions are
     shown, the JSON is valid, links work, pages are accessible).

He also asked for prompt injection and *"all related modern security concerns"* to be watched.
This became ADR-0014:
- fetched content is data, never instructions;
- every citation is verified to exist;
- contributions run no workflows with secrets;
- build efforts get a security page.

Nothing is committed yet. ADRs 0001–0014 wait on Ryan's review together.

**Clarified before commit:** a build effort's site, such as the drone's, holds only the research
on equipment, setup and development, plus the decisions made from it. The running application,
its code and its output live elsewhere. ADRs 0004 and 0012 say so; both were still in their
first review and never committed.
