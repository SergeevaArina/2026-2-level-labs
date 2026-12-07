"""
TextRank summarizer starter
"""

# pylint:disable=unused-variable, unused-import, duplicate-code

from lab_4_summarization_textrank.main import (
    NaiveSummarizer,
    SentenceEncoder,
    SentencePreprocessor,
    TextGraph,
    TextRankSummarizer,
)


def main() -> None:
    """
    Launches an implementation.

    In any case returns, None is returned
    """
    with open(
        "lab_4_summarization_textrank/assets/article_701.txt", "r", encoding="utf-8"
    ) as text_file:
        text = text_file.read()
    with open(
        "lab_4_summarization_textrank/assets/stop_words.txt", "r", encoding="utf-8"
    ) as text_file:
        stop_words = tuple(text_file.read().split("\n"))
    result = None

    preprocessor = SentencePreprocessor(stop_words, ('.', ',', '!', '?'))
    encoder = SentenceEncoder()
    sentences = preprocessor.get_sentences(text)
    encoder.encode_sentences(sentences)

    print(f"Sentence preprocession and encoding:\n")
    for sentence in sentences[:10]:
        print(f"Encoded sentance: {sentence.get_encoded()}")

    graph = TextGraph()
    graph.build(sentences)

    print()

    n_sentences = min(5, len(graph))

    naive_summarizer = NaiveSummarizer(graph)
    summary = naive_summarizer.summarize(n_sentences)
    print(f"Text summarized with NaiveSummarizer:\n")
    print(summary)

    print()
    print(f"Text summarized with TextRankSummarizer:\n")

    textrank_summarizer = TextRankSummarizer(graph)
    textrank_summarizer.train()
    summarizers = naive_summarizer, textrank_summarizer
    for _ in summarizers:
        result = textrank_summarizer.summarize(n_sentences)
        print(result)

    assert result


if __name__ == "__main__":
    main()
