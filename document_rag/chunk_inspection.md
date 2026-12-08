# Day 13 — Chunk Inspection Notes

## Document
- **Source:** `student_handbook.pdf`
- **Total PDF pages:** 92
- **Pages with extracted text:** 91
- **Chunks created:** 246
- **Embedding model:** `all-MiniLM-L6-v2`
- **Chunk size:** 800 characters
- **Chunk overlap:** 120 characters

## Retrieval Test 1 — Hostel admission rules

**Observation:** Results from pages 74–78 included rules about visitors, permitted entry, hostel timings, cleanliness and resident conduct.

**Assessment:** The retrieved evidence was relevant to the query.

## Retrieval Test 2 — Student facilities

**Observation:** Pages 72 and 49 contained information about gyms, Wi-Fi, transport, reading rooms and library facilities.

**Assessment:** The retrieved evidence was mostly relevant. Page 58, discussing disciplinary penalties and restricted facilities, was less useful for the question.

## Chunk quality issues
1. Some extracted words are broken across lines, such as `pe- nalised`.
2. Some chunks contain several different topics, reducing their focus.
3. Cover pages and the table of contents are included in the collection and may occasionally compete with substantive passages.
4. The PDF extraction skipped one page that yielded no text; this has not yet been verified as a blank page or a scanned page.

## Potential improvements
- Clean extraction artifacts where safe, without changing the meaning of rules.
- Inspect whether chunks preserve complete sentences and conditions.
- Consider structure-aware splitting and overlap tuning.
- Evaluate retrieval on more questions, including questions whose answers are absent from the handbook.
- Consider filtering, reranking or hybrid retrieval if evaluation shows that dense retrieval misses useful evidence.

## Conclusion

PDF extraction, chunking, embedding generation, persistent storage and dense retrieval worked successfully on this handbook. The initial results are promising, but retrieval quality and answer reliability require further evaluation.
