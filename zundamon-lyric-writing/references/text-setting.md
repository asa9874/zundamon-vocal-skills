# Japanese text setting

Write display text, explicit kana reading and translation separately. A compound kana such as きゃ is one mora. ん, っ and a long-vowel unit are distinct timing units for analysis. The musical segmentation of loanwords and special morae can differ from a reading's mora segmentation. Identify cases explicitly in Song Project alignment.

Use manual readings for names, invented language, ambiguous kanji, colloquial elisions and particles. The VOICEVOX text endpoint offers a contextual TTS candidate. Pronounced particle ハ/ヘ/ヲ can differ from spelling. Read the candidate aloud and verify the actual singer query. Keep intended dialect and sung delivery in mind.

Long, high notes need audition. A sustained vowel on a meaningful word often works more readily than holding a nasal or sokuon. A devoicing candidate is context-dependent and may behave differently in singing. A short high note or a reversal of lexical accent can be a useful stylistic choice. Judge both the word and its scene.

- **Peer-reviewed text setting.** Mora-based setting is a Japanese stylistic norm with documented syllable-based variation and loanword effects. [Starr and Shih](https://doi.org/10.5334/gjgl.355)
- **Popular-song corpus and listening model.** Nishimura and Nakamura analyzed 1,988 songs, 33,751 phrases and 287,396 notes. Their note-aligned syllable units sometimes share notes, and lexical and melodic directions tend to match probabilistically. In their estimates, accent rises coincided with melodic rises about 40% of the time. The units and evaluation come from their dataset. [APSIPA study](https://eita-nakamura.github.io/articles/Nishimura_MelodyEvaluationScorePrediction_APSIPA2025.pdf)
- **Historical observation.** A 647-song study reported a weak association between era and match/mismatch categories (Cramér’s V .103). [Moriguchi and Kawase](https://www.anlp.jp/proceedings/annual_meeting/2022/pdf_dir/F5-1.pdf)
- **Structural lyric research.** Watanabe et al. model transitions within verses and choruses and between them. Their content model motivates marking what changes from one line or section to the next. [PACLIC study](https://staff.aist.go.jp/m.goto/PAPER/PACLIC2014watanabe.pdf)
- **Engine contract.** The repository's VOICEVOX exporter requires a monophonic lead with one supported kana mora per emitted note, a single tempo and an initial rest. Explicit split alignment uses an authored time allocation. The inspect and synthesize APIs are the final arbiter of support. [VOICEVOX Engine](https://github.com/VOICEVOX/voicevox_engine#%E6%AD%8C%E5%94%B1%E9%9F%B3%E5%A3%B0%E5%90%88%E6%88%90)

The local 0.26.2 probe yielded the sounds for きゃ, ん, っ and てぃ. The same query endpoint returned HTTP 400 for あお on one note and for the tested score with its initial pause removed. The test verifies those cases in the installed engine. [Engine probe](../../songwriting-demos/engine-validation.json)
