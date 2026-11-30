"""
Lab 3.

Beam-search and natural language generation evaluation
"""

# pylint:disable=too-few-public-methods
from math import log
from json import load

class TextProcessor:
    """
    Handle text tokenization, encoding and decoding.

    Attributes:
        _end_of_word_token (str): A token denoting word boundary
        _storage (dict): Dictionary in the form of <token: identifier>
    """

    def __init__(self, end_of_word_token: str) -> None:
        """
        Initialize an instance of TextProcessor.

        Args:
            end_of_word_token (str): A token denoting word boundary
        """
        self._end_of_word_token = end_of_word_token
        self._storage = {end_of_word_token: 0}

    def _tokenize(self, text: str) -> tuple[str, ...] | None:
        """
        Tokenize text into unigrams, separating words with special token.

        Punctuation and digits are removed. EoW token is appended after the last word in two cases:
        1. It is followed by punctuation
        2. It is followed by space symbol

        Args:
            text (str): Original text

        Returns:
            tuple[str, ...] | None: Tokenized text

        In case of corrupt input arguments, None is returned.
        In case any of methods used return None, None is returned.
        """
        if not (isinstance(text, str) and text):
            return None

        end_of_word_token = self._end_of_word_token

        cleaned = "".join(
            sym for sym in text.lower()
            if sym if sym.isalpha() or sym.isspace()
        ).split()

        if not cleaned:
            return None

        sym_tokens = []
        for token in cleaned:
            sym_tokens.extend(token)
            sym_tokens.append(end_of_word_token)

        if text[-1].isalpha():
            sym_tokens.pop()

        return tuple(sym_tokens)

    def get_id(self, element: str) -> int | None:
        """
        Retrieve a unique identifier of an element.

        Args:
            element (str): String element to retrieve identifier for

        Returns:
            int | None: Integer identifier that corresponds to the given element

        In case of corrupt input arguments or arguments not included in storage,
        None is returned
        """
        if not isinstance(element, str):
            return None

        return self._storage.get(element)

    def get_end_of_word_token(self) -> str:  # type: ignore[empty-body]
        """
        Retrieve value stored in self._end_of_word_token attribute.

        Returns:
            str: EoW token
        """
        return self._end_of_word_token

    def get_token(self, element_id: int) -> str | None:
        """
        Retrieve an element by unique identifier.

        Args:
            element_id (int): Identifier to retrieve identifier for

        Returns:
            str | None: Element that corresponds to the given identifier

        In case of corrupt input arguments or arguments not included in storage, None is returned
        """
        if not isinstance(element_id, int):
            return None

        rev_dict = {v: k for k, v in self._storage.items()}

        return rev_dict.get(element_id)

    def encode(self, text: str) -> tuple[int, ...] | None:
        """
        Encode text.

        Tokenize text, assign each symbol an integer identifier and
        replace letters with their ids.

        Args:
            text (str): An original text to be encoded

        Returns:
            tuple[int, ...] | None: Processed text

        In case of corrupt input arguments, None is returned.
        In case any of methods used return None, None is returned.
        """
        if not isinstance(text, str):
            return None

        tokens = self._tokenize(text)

        if tokens is None:
            return None

        encoded_text = []

        for token in tokens:
            self._put(token)

            token_id = self.get_id(token)

            if token_id is None:
                return None

            encoded_text.append(token_id)

        return tuple(encoded_text)

    def _put(self, element: str) -> None:
        """
        Put an element into the storage, assign a unique id to it.

        Args:
            element (str): An element to put into storage

        In case of corrupt input arguments or invalid argument length,
        an element is not added to storage
        """
        if not isinstance(element, str) or len(element) != 1:
            return None

        if element not in self._storage:
            self._storage[element] = len(self._storage)

    def decode(self, encoded_corpus: tuple[int, ...]) -> str | None:
        """
        Decode and postprocess encoded corpus by converting integer identifiers to string.

        Special symbols are replaced with spaces (no multiple spaces in a row are allowed).
        The first letter is capitalized, resulting sequence must end with a full stop.

        Args:
            encoded_corpus (tuple[int, ...]): A tuple of encoded tokens

        Returns:
            str | None: Resulting text

        In case of corrupt input arguments, None is returned.
        In case any of methods used return None, None is returned.
        """
        if not (
            isinstance(encoded_corpus, tuple)
            and encoded_corpus
            and all(isinstance(token_id, int) for token_id in encoded_corpus)
        ):
            return None

        decoded_corpus = self._decode(encoded_corpus)

        if decoded_corpus is None:
            return None

        decoded_text = self._postprocess_decoded_text(decoded_corpus)

        if decoded_text is None:
            return None

        return decoded_text

    def fill_from_ngrams(self, content: dict) -> None:
        """
        Fill internal storage with letters from external JSON.

        Args:
            content (dict): ngrams from external JSON
        """
        if not (isinstance(content, dict) and content):
            return None

        freq = content.get('freq')

        if not isinstance(freq, dict) or not freq:
            return None

        for ngram in list(freq.keys()):
            for sym in ngram:
                if (
                    sym.isalpha()
                    and sym.lower() not in self._storage
                ):
                    self._put(sym.lower())

    def _decode(self, corpus: tuple[int, ...]) -> tuple[str, ...] | None:
        """
        Decode sentence by replacing ids with corresponding letters.

        Args:
            corpus (tuple[int, ...]): A tuple of encoded tokens

        Returns:
            tuple[str, ...] | None: Sequence with decoded tokens

        In case of corrupt input arguments, None is returned.
        In case any of methods used return None, None is returned.
        """
        if not (
            isinstance(corpus, tuple)
            and corpus
            and all(isinstance(token_id, int) for token_id in corpus)
        ):
            return None

        decoded_text = []

        for token_id in corpus:
            token = self.get_token(token_id)

            if token is None:
                return None

            decoded_text.append(token)

        return tuple(decoded_text)

    def _postprocess_decoded_text(self, decoded_corpus: tuple[str, ...]) -> str | None:
        """
        Convert decoded sentence into the string sequence.

        Special symbols are replaced with spaces (no multiple spaces in a row are allowed).
        The first letter is capitalized, resulting sequence must end with a full stop.

        Args:
            decoded_corpus (tuple[str, ...]): A tuple of decoded tokens

        Returns:
            str | None: Resulting text

        In case of corrupt input arguments, None is returned
        """
        if not (
            isinstance(decoded_corpus, tuple)
            and decoded_corpus
            and all(isinstance(token, str) for token in decoded_corpus)
        ):
            return None

        eow = self._end_of_word_token

        symbols = []

        for sym in decoded_corpus:
            if sym == eow:
                symbols.append(" ")
            else:
                symbols.append(sym)

        text = "".join(symbols)

        text = " ".join(text.split())

        if not text:
            return None

        text = text[0].upper() + text[1:]

        if not text.endswith("."):
            text += "."

        return text

class WordProcessor(TextProcessor):
    """
    Handle text tokenization, encoding and decoding on the level of words.

    Attributes:
        _end_of_word_token (str): A token denoting sentence boundary
        _storage (dict): Dictionary in the form of <token: identifier>
    """

    def _tokenize(self, text: str) -> tuple[str, ...] | None:
        """
        Tokenize text into words, separating sentences with special token.

        Punctuation and digits are removed. Special token is appended after the word
        that ends a sentence, i.e. is followed by '.', '!' or '?'.

        Args:
            text (str): Original text

        Returns:
            tuple[str, ...] | None: Tokenized text

        In case of corrupt input arguments, None is returned.
        In case text does not contain any words, None is returned.
        """
        if not (isinstance(text, str) and text):
            return None

        eow = self._end_of_word_token

        symbols = []
        for sym in text.lower():
            if sym == "'":
                continue
            if sym in ".!?":
                symbols.append(" " + eow + " ")
            elif sym.isalpha() or sym.isspace():
                symbols.append(sym)
            else:
                symbols.append(" ")

        parts = "".join(symbols).split()

        tokens = []
        for part in parts:
            if part == eow:
                if tokens and tokens[-1] == eow:
                    continue
                tokens.append(eow)
            else:
                tokens.append(part)

        if not tokens or all(token == eow for token in tokens):
            return None

        return tuple(tokens)

    def _put(self, element: str) -> None:
        """
        Put a word into the storage, assign a unique id to it.

        Args:
            element (str): A word to put into storage

        In case of corrupt input arguments, an element is not added to storage
        """
        if not isinstance(element, str) or not element:
            return

        if element not in self._storage:
            self._storage[element] = len(self._storage)

    def _postprocess_decoded_text(self, decoded_corpus: tuple[str, ...]) -> str | None:
        """
        Convert decoded sequence of words into the string sequence.

        Words are separated with spaces, special tokens are replaced with full stops.
        Each sentence is capitalized, resulting sequence must end with a full stop.

        Args:
            decoded_corpus (tuple[str, ...]): A tuple of decoded tokens

        Returns:
            str | None: Resulting text

        In case of corrupt input arguments, None is returned.
        In case decoded corpus does not contain any words, None is returned.
        """
        if not (
            isinstance(decoded_corpus, tuple)
            and decoded_corpus
            and all(isinstance(token, str) for token in decoded_corpus)
        ):
            return None

        eow = self._end_of_word_token

        sentences = []
        current_words = []

        for token in decoded_corpus:
            if token == eow:
                if current_words:
                    sentences.append(current_words)
                    current_words = []
            else:
                current_words.append(token)

        if current_words:
            sentences.append(current_words)

        if not sentences:
            return None

        result_parts = []
        for words in sentences:
            sentence = " ".join(words)
            sentence = sentence[0].upper() + sentence[1:]
            result_parts.append(sentence)

        text = ". ".join(result_parts)

        if not text.endswith("."):
            text += "."

        return text

class NGramLanguageModel:
    """
    Store language model by n_grams, predict the next token.

    Attributes:
        __n_gram_size (int): A size of n-grams to use for language modelling
        _n_gram_frequencies (dict): Frequencies for n-grams
        _encoded_corpus (tuple): Encoded text
    """

    def __init__(self, encoded_corpus: tuple | None, n_gram_size: int) -> None:
        """
        Initialize an instance of NGramLanguageModel.

        Args:
            encoded_corpus (tuple | None): Encoded text
            n_gram_size (int): A size of n-grams to use for language modelling
        """
        self._encoded_corpus = encoded_corpus
        self.__n_gram_size = n_gram_size
        self._n_gram_frequencies = {}

    def get_n_gram_size(self) -> int:  # type: ignore[empty-body]
        """
        Retrieve value stored in self.__n_gram_size attribute.

        Returns:
            int: Size of stored n_grams
        """
        return self.__n_gram_size

    def set_n_grams(self, frequencies: dict) -> None:
        """
        Setter method for n-gram frequencies.

        Args:
            frequencies (dict): Computed in advance frequencies for n-grams
        """
        if not (
            isinstance(frequencies, dict)
            and frequencies
            and all(
                isinstance(key, tuple) and isinstance(value, float)
                for key, value in frequencies.items()
                )
            ):
            return None

        self._n_gram_frequencies = frequencies

    def build(self) -> bool:
        """
        Fill attribute `_n_gram_frequencies` from encoded corpus.

        Encoded corpus is stored in the attribute `_encoded_corpus`

        Returns:
            bool: True if attribute is filled successfully, otherwise False

        In case of corrupt input arguments or methods used return None,
        False is returned
        """
        if not(
            isinstance(self._encoded_corpus, tuple)
            and self._encoded_corpus
            and all(
                isinstance(token_id, int)
                for token_id in self._encoded_corpus
                )
            ):
            return False

        if not isinstance(self.get_n_gram_size(), int) or self.get_n_gram_size() < 2:
            return False

        n_grams = self._extract_n_grams(self._encoded_corpus)

        if not n_grams:
            return False

        n_gram_counts = {}
        sum_in_context = {}

        for n_gram in n_grams:
            n_gram_counts[n_gram] = n_gram_counts.get(n_gram, 0) + 1
            sum_in_context[n_gram[:-1]] = sum_in_context.get(n_gram[:-1], 0) + 1

        self._n_gram_frequencies = {}

        for n_gram, freq in n_gram_counts.items():
            self._n_gram_frequencies[n_gram] = freq / sum_in_context[n_gram[:-1]]

        return True

    def generate_next_token(self, sequence: tuple[int, ...]) -> dict | None:
        """
        Retrieve tokens that can continue the given sequence along with their probabilities.

        Args:
            sequence (tuple[int, ...]): A sequence to match beginning of NGrams for continuation

        Returns:
            dict | None: Possible next tokens with their probabilities

        In case of corrupt input arguments, None is returned
        """
        if not (
            isinstance(sequence, tuple)
            and sequence
            and all(
                isinstance(token_id, int)
                for token_id in sequence
                )
            ):
            return None

        if not self._n_gram_frequencies:
            return None

        n_gram_size = self.get_n_gram_size()

        if not isinstance(n_gram_size, int) or n_gram_size < 2:
            return None

        context_len = n_gram_size - 1

        if len(sequence) < context_len:
            return None

        context = sequence[-context_len:]

        result = {}
        for n_gram, prob in self._n_gram_frequencies.items():
            if n_gram[:-1] == context:
                result[n_gram[-1]] = prob

        return result

    def _extract_n_grams(
        self, encoded_corpus: tuple[int, ...]
    ) -> tuple[tuple[int, ...], ...] | None:
        """
        Split encoded sequence into n-grams.

        Args:
            encoded_corpus (tuple[int, ...]): A tuple of encoded tokens

        Returns:
            tuple[tuple[int, ...], ...] | None: A tuple of extracted n-grams

        In case of corrupt input arguments, None is returned
        """
        n_gram_size = self.get_n_gram_size()

        if not (
            isinstance(encoded_corpus, tuple)
            and encoded_corpus
            and all(
                isinstance(token_id, int)
                for token_id in encoded_corpus
                )
            ):
            return None

        if not isinstance(n_gram_size, int) or n_gram_size < 1:
            return None

        if len(encoded_corpus) < n_gram_size:
            return None

        return tuple(
            encoded_corpus[i : i + n_gram_size]
            for i in range(len(encoded_corpus) - n_gram_size + 1)
        )

class GreedyTextGenerator:
    """
    Greedy text generation by N-grams.

    Attributes:
        _model (NGramLanguageModel): A language model to use for text generation
        _text_processor (TextProcessor): A TextProcessor instance to handle text processing
    """

    def __init__(self, language_model: NGramLanguageModel, text_processor: TextProcessor) -> None:
        """
        Initialize an instance of GreedyTextGenerator.

        Args:
            language_model (NGramLanguageModel): A language model to use for text generation
            text_processor (TextProcessor): A TextProcessor instance to handle text processing
        """
        self._model = language_model
        self._text_processor = text_processor

    def run(self, prompt: str, seq_len: int) -> str | None:
        """
        Generate sequence based on NGram language model and prompt provided.

        Args:
            prompt (str): Beginning of sequence
            seq_len (int): Number of tokens to generate

        Returns:
            str | None: Generated sequence

        In case of corrupt input arguments or methods used return None,
        None is returned
        """
        if not (
            isinstance(prompt, str) and prompt
            and isinstance(seq_len, int)
            and seq_len > 0
        ):
            return None

        encoded_seq = self._text_processor.encode(prompt)

        if encoded_seq is None:
            return None

        n_gram_size = self._model.get_n_gram_size()
        context_size = n_gram_size - 1

        if len(encoded_seq) < context_size:
            return None

        encoded_seq_copy = list(encoded_seq)

        for _ in range(seq_len):
            candidates = self._model.generate_next_token(tuple(encoded_seq_copy))
            if not candidates:
                break

            best_token = max(
                candidates.items(),
                key=lambda item: (item[1], item[0])
            )[0]

            encoded_seq_copy.append(best_token)

        return self._text_processor.decode(tuple(encoded_seq_copy))

class BeamSearcher:
    """
    Beam Search algorithm for diverse text generation.

    Attributes:
        _beam_width (int): Number of candidates to consider at each step
        _model (NGramLanguageModel): A language model to use for next token prediction
    """

    def __init__(self, beam_width: int, language_model: NGramLanguageModel) -> None:
        """
        Initialize an instance of BeamSearcher.

        Args:
            beam_width (int): Number of candidates to consider at each step
            language_model (NGramLanguageModel): A language model to use for next token prediction
        """
        self._beam_width = beam_width
        self._model = language_model

    def get_next_token(self, sequence: tuple[int, ...]) -> list[tuple[int, float]] | None:
        """
        Retrieve candidate tokens for sequence continuation.

        Candidates are sorted by probability and then by token in descending order.
        Number of tokens retrieved must not be bigger than beam width parameter.

        The return value has the following format: [(token, probability), ...].

        Args:
            sequence (tuple[int, ...]): Base sequence to continue

        Returns:
            list[tuple[int, float]] | None: Tokens to use for base sequence continuation

        In case of corrupt input arguments or methods used return None.
        """
        if not (
            isinstance(sequence, tuple)
            and sequence
            and all(isinstance(sym, int) for sym in sequence)
        ):
            return None

        next_tokens = self._model.generate_next_token(sequence)

        if next_tokens is None:
            return None

        if not next_tokens:
            return []

        possible_tokens = sorted(
            next_tokens.items(),
            key=lambda item: (-item[1], -item[0])
        )

        return possible_tokens[:self._beam_width]

    def continue_sequence(
        self,
        sequence: tuple[int, ...],
        next_tokens: list[tuple[int, float]],
        sequence_candidates: dict[tuple[int, ...], float],
    ) -> dict[tuple[int, ...], float] | None:
        """
        Generate new sequences from the base sequence with next tokens provided.

        The base sequence is deleted after continued variations are added.

        Args:
            sequence (tuple[int, ...]): Base sequence to continue
            next_tokens (list[tuple[int, float]]): Token for sequence continuation
            sequence_candidates (dict[tuple[int, ...], float]):
                Storage with all sequences generated

        Returns:
            dict[tuple[int, ...], float] | None: Updated sequence candidates

        In case of corrupt input arguments or unexpected behaviour of methods used return None.
        """
        if not (
            isinstance(sequence, tuple) and sequence
            and all(
                isinstance(sym, int) for sym in sequence
            )
            and isinstance(next_tokens, list) and next_tokens
            and all(
                isinstance(t, tuple) and len(t) == 2 for t in next_tokens
            )
            and isinstance(sequence_candidates, dict) and sequence_candidates
        ):
            return None

        if len(next_tokens) > self._beam_width:
            return None

        for i, j in next_tokens:
            if not(isinstance(i, int) and isinstance(j, float)):
                return None

        if sequence not in sequence_candidates:
            return None

        for key, value in sequence_candidates.items():
            if not (
                isinstance(key, tuple)
                and all(isinstance(t, int) for t in key)
                and isinstance(value, float)
                and value >= 0
            ):
                return None

        penalty = sequence_candidates[sequence]
        upd_candidates = dict(sequence_candidates)

        for token, prob in next_tokens:
            new_sequence = sequence + (token,)
            upd_candidates[new_sequence] = penalty - log(prob)

        del upd_candidates[sequence]

        return upd_candidates

    def prune_sequence_candidates(
        self, sequence_candidates: dict[tuple[int, ...], float]
    ) -> dict[tuple[int, ...], float] | None:
        """
        Remove those sequence candidates that do not make top-N most probable sequences.

        Args:
            sequence_candidates (dict[tuple[int, ...], float]): Current candidate sequences

        Returns:
            dict[tuple[int, ...], float] | None: Pruned sequences

        In case of corrupt input arguments return None.
        """
        if not(
            isinstance(sequence_candidates, dict) and sequence_candidates
        ):
            return None

        for key, value in sequence_candidates.items():
            if not (
                isinstance(key, tuple)
                and all(isinstance(t, int) for t in key)
                and isinstance(value, float)
                and value >= 0
            ):
                return None

        sorted_candidates = sorted(
            sequence_candidates.items(),
            key=lambda item: (item[1], item[0])
        )

        return dict(sorted_candidates[:self._beam_width])

class BeamSearchTextGenerator:
    """
    Class for text generation with BeamSearch.

    Attributes:
        _language_model (NGramLanguageModel): Language model for next token prediction
        _text_processor (TextProcessor): A TextProcessor instance to handle text processing
        _beam_width (int): Beam width parameter for generation
        beam_searcher (BeamSearcher): Searcher instance for the language model
    """

    def __init__(
        self, language_model: NGramLanguageModel, text_processor: TextProcessor, beam_width: int
    ) -> None:
        """
        Initializes an instance of BeamSearchTextGenerator.

        Args:
            language_model (NGramLanguageModel): Language model to use for text generation
            text_processor (TextProcessor): A TextProcessor instance to handle text processing
            beam_width (int): Beam width parameter for generation
        """
        self._language_model = language_model
        self._text_processor = text_processor
        self._beam_width = beam_width
        self.beam_searcher = BeamSearcher(
            beam_width=beam_width,
            language_model=language_model,
        )


    def run(self, prompt: str, seq_len: int) -> str | None:
        """
        Generate sequence based on NGram language model and prompt provided.

        Args:
            prompt (str): Beginning of sequence
            seq_len (int): Number of tokens to generate

        Returns:
            str | None: Generated sequence

        In case of corrupt input arguments or methods used return None,
        None is returned
        """
        if not (
            isinstance(prompt, str) and prompt
            and isinstance(seq_len, int)
            and seq_len > 0
        ):
            return None

        encoded = self._text_processor.encode(prompt)

        if not encoded:
            return None

        candidates = {encoded: 0.0}

        for _ in range(seq_len):
            candidates_copy = {}

            for sequence, prob in candidates.items():
                next_tokens = self._get_next_token(sequence)

                if next_tokens is None:
                    return None

                if not next_tokens:
                    candidates_copy[sequence] = prob
                    continue

                single = {sequence: prob}

                upd_candidates = self.beam_searcher.continue_sequence(
                    sequence,
                    next_tokens,
                    single
                )

                if upd_candidates is None:
                    candidates_copy[sequence] = prob
                    continue

                for seq, seq_prob in upd_candidates.items():
                    if (
                        seq not in candidates_copy
                        or seq_prob < candidates_copy[seq]
                    ):
                        candidates_copy[seq] = seq_prob

            if not candidates_copy:
                break

            pruned_candidates = (
                self.beam_searcher.prune_sequence_candidates(
                candidates_copy
                )
            )

            if pruned_candidates is None:
                return None

            candidates = pruned_candidates

        best_sequence = min(
            candidates,
            key=lambda sequence: candidates[sequence]
        )

        return self._text_processor.decode(best_sequence)

    def _get_next_token(
        self, sequence_to_continue: tuple[int, ...]
    ) -> list[tuple[int, float]] | None:
        """
        Retrieve next tokens for sequence continuation.

        Args:
            sequence_to_continue (tuple[int, ...]): Sequence to continue

        Returns:
            list[tuple[int, float]] | None: Next tokens for sequence
            continuation

        In case of corrupt input arguments return None.
        """
        return self.beam_searcher.get_next_token(sequence_to_continue)

class NGramLanguageModelReader:
    """
    Factory for loading language models ngrams from external JSON.

    Attributes:
        _json_path (str): Local path to assets file
        _eow_token (str): Special token for text processor
        _text_processor (TextProcessor): A TextProcessor instance to handle text processing
    """

    def __init__(self, json_path: str, eow_token: str) -> None:
        """
        Initialize reader instance.

        Args:
            json_path (str): Local path to assets file
            eow_token (str): Special token for text processor
        """
        self._json_path = json_path
        self._eow_token = eow_token

        with open(self._json_path, encoding="utf-8") as json_file:
            self._content = load(json_file)
        self._text_processor = TextProcessor(eow_token)
        self._text_processor.fill_from_ngrams(self._content)

    def load(self, n_gram_size: int) -> NGramLanguageModel | None:
        """
        Fill attribute `_n_gram_frequencies` from dictionary with N-grams.

        The N-grams taken from dictionary must be cleaned from digits and punctuation,
        their length must match n_gram_size, and spaces must be replaced with EoW token.

        Args:
            n_gram_size (int): Size of ngram

        Returns:
            NGramLanguageModel | None: Built language model.

        In case of corrupt input arguments or unexpected behaviour of methods used,
        None is returned.
        """
        if not (isinstance(n_gram_size, int) and n_gram_size >= 2):
            return None

        freq = self._content.get("freq")
        if not (isinstance(freq, dict) and freq):
            return None

        eow_id = self._text_processor.get_id(self._eow_token)

        counts = {}
        context_counts = {}

        for ngram, count in freq.items():
            if not isinstance(ngram, str) or not ngram:
                continue
            if not isinstance(count, (int, float)):
                continue

            encoded_tokens = []
            valid = True

            for sym in ngram.lower():
                if sym.isalpha():
                    sym_id = self._text_processor.get_id(sym)
                    if sym_id is None:
                        valid = False
                        break
                    encoded_tokens.append(sym_id)
                elif sym.isspace():
                    if eow_id is None:
                        valid = False
                        break
                    encoded_tokens.append(eow_id)

            if not valid or len(encoded_tokens) != n_gram_size:
                continue

            key = tuple(encoded_tokens)
            counts[key] = counts.get(key, 0) + count
            context_counts[key[:-1]] = context_counts.get(key[:-1], 0) + count

        encoded_frequencies = {
            key: total / context_counts[key[:-1]]
            for key, total in counts.items()
        }

        model = NGramLanguageModel(None, n_gram_size)
        model.set_n_grams(encoded_frequencies)

        return model

    def get_text_processor(self) -> TextProcessor:  # type: ignore[empty-body]
        """
        Get method for the processor created for the current JSON file.

        Returns:
            TextProcessor: processor created for the current JSON file.
        """
        return self._text_processor


class BackOffGenerator:
    """
    Language model for back-off based text generation.

    Attributes:
        _language_models (dict[int, NGramLanguageModel]): Language models for next token prediction
        _text_processor (TextProcessor): A TextProcessor instance to handle text processing
    """

    def __init__(
        self, language_models: tuple[NGramLanguageModel, ...], text_processor: TextProcessor
    ) -> None:
        """
        Initializes an instance of BackOffGenerator.

        Args:
            language_models (tuple[NGramLanguageModel, ...]):
                Language models to use for text generation
            text_processor (TextProcessor): A TextProcessor instance to handle text processing
        """
        self._language_models = {
            language_model.get_n_gram_size(): language_model
            for language_model in language_models
        }
        self._text_processor = text_processor

    def run(self, prompt: str, seq_len: int) -> str | None:
        """
        Generate sequence based on NGram language model and prompt provided.

        Args:
            prompt (str): Beginning of sequence
            seq_len (int): Number of tokens to generate

        Returns:
            str | None: Generated sequence

        In case of corrupt input arguments or methods used return None,
        None is returned
        """
        if not (
            isinstance(prompt, str) and prompt
            and isinstance(seq_len, int) and seq_len > 0
        ):
            return None

        encoded_prompt = self._text_processor.encode(prompt)

        if encoded_prompt is None:
            return None

        sequence = list(encoded_prompt)
        for _ in range(seq_len):
            candidates = self._get_next_token(tuple(sequence))

            if candidates is None:
                return None

            if not candidates:
                break

            best_token_id = max(
               candidates.items(),
                key=lambda item: (item[1], item[0])
            )[0]
            sequence.append(best_token_id)

        return self._text_processor.decode(tuple(sequence))

    def _get_next_token(self, sequence_to_continue: tuple[int, ...]) -> dict[int, float] | None:
        """
        Retrieve next tokens for sequence continuation.

        Args:
            sequence_to_continue (tuple[int, ...]): Sequence to continue

        Returns:
            dict[int, float] | None: Next tokens for sequence continuation

        In case of corrupt input arguments return None.
        """
        if not (
            isinstance(sequence_to_continue, tuple)
            and sequence_to_continue
        ):
            return None

        for n_gram_size in sorted(self._language_models, reverse=True):
            model = self._language_models[n_gram_size]
            candidates = model.generate_next_token(sequence_to_continue)

            if candidates:
                return candidates

        return None
