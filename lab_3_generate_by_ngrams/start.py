"""
Generation by NGrams starter
"""

# pylint:disable=too-many-locals, unused-import, unused-variable
from lab_3_generate_by_ngrams.main import (
    BackOffGenerator,
    BeamSearchTextGenerator,
    GreedyTextGenerator,
    NGramLanguageModel,
    NGramLanguageModelReader,
    TextProcessor,
    WordProcessor,
)

def main() -> None:
    """
    Launches an implementation.

    In any case returns, None is returned
    """
    with open(
        "./lab_3_generate_by_ngrams/assets/Harry_Potter.txt", "r", encoding="utf-8"
    ) as text_file:
        text = text_file.read()
    result = None

    text_processor = TextProcessor('_')
    encoded_text = text_processor.encode(text)

    if encoded_text is None:
        return

    result = text_processor.decode(encoded_text)

    if result is None:
        return

    print(
        f"Encoded text:\n{encoded_text[:200]}\n"
        f"Decoded text:\n{result[:200]}\n"
    )
    print("_" * 140)

    model = NGramLanguageModel(
        encoded_corpus=encoded_text,
        n_gram_size=7
    )
    build_model = model.build()
    if build_model is True:
        print("Language model has built")
    else:
        print("Oh, no! You have problems")

    print("_" * 140)

    greedy_generator = GreedyTextGenerator(model, text_processor)
    greedy_generated_text = greedy_generator.run(
        prompt="Vernon",
        seq_len=51
    )
    print(
        f"Generated text:\n"
        f"{greedy_generated_text}\n"
    )
    print("_" * 140)

    greedy_generated_text = greedy_generator.run(
        prompt="Harry looked at",
        seq_len=60)
    print(
        f"Generated text:\n"
        f"{greedy_generated_text}\n"
        )
    print("_" * 140)

    beam_generator = BeamSearchTextGenerator(
        language_model=model,
        text_processor=text_processor,
        beam_width=7)

    beam_generated_text = beam_generator.run(
        prompt="Vernon",
        seq_len=56)
    print(
        f"Beam generated text:\n"
        f"{beam_generated_text}\n"
    )
    print("_" * 140)

    reader = NGramLanguageModelReader(
        json_path="./lab_3_generate_by_ngrams/assets/en_own.json",
        eow_token="_"
    )

    models = []

    for ngram_size in (2, 3, 4):
        loaded_model = reader.load(ngram_size)
        if loaded_model is not None:
            models.append(loaded_model)

    backoff_generator = BackOffGenerator(
        tuple(models),
        reader.get_text_processor()
    )
    backoff_generated_text = backoff_generator.run(
        prompt="Vernon",
        seq_len=100)
    print(backoff_generated_text)
    print("_" * 140)


    prompt = 'Harry looked at'

    word_processor = WordProcessor('<eos>')
    encoded_words = word_processor.encode(text)

    if encoded_words is None:
        return

    word_models = {}
    for ngram_size in (2, 3, 4):
        word_model = NGramLanguageModel(encoded_words, ngram_size)
        if word_model.build():
            word_models[ngram_size] = word_model

    word_greedy_generator = GreedyTextGenerator(
        language_model=word_models[4],
        text_processor=word_processor)

    word_greedy_text = word_greedy_generator.run(
        prompt=prompt,
        seq_len=12)
    print(f"Greedy: {word_greedy_text}")

    word_beam_generator = BeamSearchTextGenerator(
        language_model=word_models[4],
        text_processor=word_processor,
        beam_width=3)

    word_beam_text = word_beam_generator.run(
        prompt=prompt,
        seq_len=12)
    print(f"Beam Search: {word_beam_text}")

    word_backoff_generator = BackOffGenerator(
        language_models=(word_models[2], word_models[3], word_models[4]),
        text_processor=word_processor)

    word_backoff_text = word_backoff_generator.run(
        prompt=prompt,
        seq_len=12)
    print(f"BackOff: {word_backoff_text}")
    assert result


if __name__ == "__main__":
    main()
