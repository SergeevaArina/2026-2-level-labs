"""
Lab 4
Summarize text using TextRank algorithm

.. py:class:: EncodedSentence

   Type alias representing an encoded sentence as a tuple of integers.

.. py:class:: PreprocessedSentence

   Type alias representing a preprocessed sentence as a tuple of strings.
"""

# pylint:disable=too-few-public-methods, unused-argument, super-init-not-called
import re
from typing import Sequence

PreprocessedSentence = tuple[str, ...]
EncodedSentence = tuple[int, ...]


class IncorrectArgumentError(ValueError):
    """Raised when a provided input has an invalid type or value."""


class TextGraphError(IncorrectArgumentError):
    """Raised when an invalid graph operation or vertex lookup occurs."""


class Sentence:
    """
    An abstraction over a real-world sentence.

    Attributes:
        _text (str): The text of the sentence.
        _position (int): The position of the sentence in the text.
        _preprocessed (PreprocessedSentence): Preprocessed representation of the sentence.
        _encoded (EncodedSentence): Encoded representation of the sentence.
    """

    def __init__(self, text: str, position: int) -> None:
        """
        Initializes a sentence with its text and position.

        Args:
            text (str): Text of the sentence.
            position (int): Position of the sentence in the text.
        """
        if not(
            isinstance(text, str)
            and isinstance(position, int)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        self._text = text
        self._position = position
        self._text = text
        self._preprocessed: PreprocessedSentence = ()
        self._encoded: EncodedSentence = ()

    def __eq__(self, other: object) -> bool:
        """
        Checks equality between two Sentence instances.

        Args:
            other (object): Another object to compare.

        Returns:
            bool: True if both are Sentence instances with the same text and position,
              otherwise False.
        """
        if not isinstance(other, Sentence):
            raise IncorrectArgumentError("Incorrect input value")

        return self._text == other._text and self._position == other._position

    def __hash__(self) -> int:
        """
        Returns a hash value for the Sentence instance.

        Returns:
            int: Hash value based on the text and position.
        """
        return hash((self._text, self._position))

    def __str__(self) -> str:
        """
        Returns a string representation of the sentence.

        Returns:
            str: String representation of the sentence.
        """
        return f"Sentence(text='{self._text}', position={self._position})"

    def get_encoded(self) -> EncodedSentence:
        """
        Returns the encoded representation of the sentence.

        Returns:
            EncodedSentence: Encoded sequence of integers.
        """
        return self._encoded

    def get_position(self) -> int:
        """
        Returns the position of the sentence in the text.

        Returns:
            int: Position of the sentence.
        """
        return self._position

    def get_preprocessed(self) -> PreprocessedSentence:
        """
        Returns the preprocessed representation of the sentence.

        Returns:
            PreprocessedSentence: Preprocessed sequence of tokens.
        """
        return self._preprocessed

    def get_text(self) -> str:
        """
        Returns the text of the sentence.

        Returns:
            str: Text of the sentence.
        """
        return self._text

    def set_encoded(self, encoded_sentence: EncodedSentence) -> None:
        """
        Sets the encoded representation of the sentence.

        Args:
            encoded_sentence (EncodedSentence): Encoded sequence of integers.
        """
        if not(
            isinstance(encoded_sentence, tuple)
            and all(
                isinstance(symbol, int)
                for symbol in encoded_sentence
            )
        ):
            raise IncorrectArgumentError("Incorrect input value")

        self._encoded = encoded_sentence

    def set_preprocessed(self, preprocessed_sentence: PreprocessedSentence) -> None:
        """
        Sets the preprocessed representation of the sentence.

        Args:
            preprocessed_sentence (PreprocessedSentence): Preprocessed sequence of tokens.
        """
        if not(
            isinstance(preprocessed_sentence, tuple)
            and all(
                isinstance(token, str)
                for token in preprocessed_sentence)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        self._preprocessed = preprocessed_sentence

class SentencePreprocessor:
    """
    Class for sentence preprocessing.

    Attributes:
        _stop_words (Sequence[str]): Insignificant words to remove from tokens.
        _punctuation (Sequence[str]): Punctuation symbols to remove during text cleaning.
    """

    def __init__(self, stop_words: Sequence[str], punctuation: Sequence[str]) -> None:
        """
        Initializes the text preprocessor.

        Args:
            stop_words (Sequence[str]): Insignificant words to remove from tokens.
            punctuation (Sequence[str]): Punctuation symbols to remove during text cleaning.
        """
        if not(
            isinstance(stop_words, (list, tuple))
            and all(isinstance(word, str) for word in stop_words)
            and isinstance(punctuation, (list, tuple))
            and all(isinstance(symbol, str) for symbol in punctuation)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        self._stop_words = stop_words
        self._punctuation = punctuation

    def __str__(self) -> str:
        """
        Returns a string representation of the preprocessor.

        Returns:
            str: String representation of the preprocessor.
        """
        return(
            f"SentencePreprocessor("
            f"stop_words={len(self._stop_words)}, "
            f"punctuation={len(self._punctuation)})"
        )

    def _clean_and_tokenize(self, text: str) -> tuple[str, ...]:
        """
        Removes punctuation, converts text to lowercase, and splits it into tokens.

        Args:
            text (str): Raw text.

        Returns:
            tuple[str, ...]: Clean lowercase tokens.
        """
        if not isinstance(text, str):
            raise IncorrectArgumentError("Incorrect input value")

        cleaned_text = text
        for punctuation in self._punctuation:
            cleaned_text = cleaned_text.replace(punctuation, "")

        return tuple(cleaned_text.lower().split())

    def _preprocess_sentences(self, sentences: Sequence[Sentence]) -> None:
        """
        Preprocesses a sequence of sentences and stores their token representations.

        Args:
            sentences (Sequence[Sentence]): Sequence of sentences to preprocess.
        """
        if not (
            isinstance(sentences, Sequence)
            and all(
                isinstance(sentence, Sentence)
                for sentence in sentences
            )
        ):
            raise IncorrectArgumentError("Incorrect input value")

        for sentence in sentences:
            sentence.set_preprocessed(self.preprocess_text(sentence.get_text()))

    def _remove_stop_words(self, tokens: Sequence[str]) -> tuple[str, ...]:
        """
        Removes stop words from a sequence of tokens.

        Args:
            tokens (Sequence[str]): Sequence of tokens containing stop words.

        Returns:
            tuple[str, ...]: Sequence of tokens without stop words.
        """
        if not (
            isinstance(tokens, Sequence)
            and all(isinstance(token, str) for token in tokens)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        return tuple(token for token in tokens if token not in self._stop_words)

    def _split_by_sentence(self, text: str) -> tuple[Sentence, ...]:
        """
        Splits the provided text into sentences.

        Args:
            text (str): Raw text to split.

        Returns:
            tuple[Sentence, ...]: Sequence of sentences extracted from the text.
        """
        if not isinstance(text, str):
            raise IncorrectArgumentError("Incorrect input value")

        cleaned = re.sub(r"\s+", " ", text.strip())
        raw = re.split(r"(?<=[.!?…])\s+(?=[А-ЯЁA-Z])", cleaned)

        return tuple(
            Sentence(sentence, position)
            for position, sentence in enumerate(
                s for s in raw if s
            )
        )

    def get_sentences(self, text: str) -> tuple[Sentence, ...]:
        """
        Splits the provided text into sentences and preprocesses them.

        Args:
            text (str): Raw text to split and preprocess.

        Returns:
            tuple[Sentence, ...]: Sequence of preprocessed sentences extracted from the text.
        """
        if not isinstance(text, str):
            raise IncorrectArgumentError("Incorrect input value")

        sentences = self._split_by_sentence(text)
        self._preprocess_sentences(sentences)
        return sentences

    def preprocess_text(self, text: str) -> tuple[str, ...]:
        """
        Produces filtered, clean, lowercase tokens from raw text.

        Args:
            text (str): Raw text.

        Returns:
            tuple[str, ...]: Clean lowercase tokens without stop words.
        """
        if not isinstance(text, str):
            raise IncorrectArgumentError("Incorrect input value")

        sentenses = self._clean_and_tokenize(text)
        return self._remove_stop_words(sentenses)

class SentenceEncoder:
    """
    A class to encode string sequences into matching integer sequences.

    Attributes:
        _word2id (dict[str, int]): Maps words to integers.
        _id2word (dict[int, str]): Maps integers to words.
        last (int): Counter for the last assigned identifier.
    """

    def __init__(self) -> None:
        """
        Initializes the sentence encoder.
        """
        self._word2id = {}
        self._id2word = {}
        self.last = 999

    def __str__(self) -> str:
        """
        Returns a string representation of the encoder.

        Returns:
            str: String representation of the encoder.
        """
        return f"SentenceEncoder(vocabulary_size={len(self._word2id)})"

    def _learn_indices(self, tokens: Sequence[str]) -> None:
        """
        Creates mappings between words and their integer equivalents.

        Args:
            tokens (Sequence[str]): Sequence of string tokens.
        """
        if not(
            isinstance(tokens, Sequence)
            and all(isinstance(token, str) and token for token in tokens)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        for token in tokens:
            if token not in self._word2id:
                self.last += 1
                self._word2id[token] = self.last
                self._id2word[self.last] = token

    def encode_sentences(self, sentences: Sequence[Sentence]) -> None:
        """
        Encodes the preprocessed tokens of each sentence.

        Args:
            sentences (Sequence[Sentence]): Sequence of sentences to encode.
        """
        if not(
            isinstance(sentences, Sequence)
            and all(isinstance(sentence, Sentence) for sentence in sentences)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        for sentence in sentences:
            preprocessed = sentence.get_preprocessed()
            self._learn_indices(preprocessed)
            encoded = tuple(self._word2id[token] for token in preprocessed)
            sentence.set_encoded(encoded)

def calculate_similarity(sequence: Sequence, other_sequence: Sequence) -> float:
    """
    Calculates the similarity between two sequences using the Jaccard index.

    Args:
        sequence (Sequence): First sequence of items.
        other_sequence (Sequence): Second sequence of items.

    Returns:
        float: Jaccard similarity score between the two sequences.
    """
    if not(
        isinstance(sequence, Sequence)
        and isinstance(other_sequence, Sequence)
    ):
        raise IncorrectArgumentError("Incorrect input value")

    if not(sequence and other_sequence):
        return 0.0

    return float(
        len(set(sequence) & set(other_sequence)) / len(set(sequence) | set(other_sequence))
    )

class TextGraph:
    """
    A class to represent relations between sentences.

    Attributes:
        _vertices (list[Sentence]): List of sentence vertices in the graph.
        _matrix (list[list[float]]): Similarity matrix representing edges between vertices.
    """

    def __init__(self) -> None:
        """
        Initializes an empty similarity graph.
        """
        self._vertices: list[Sentence] = []
        self._matrix: list[list[float]] = []

    def __len__(self) -> int:
        """
        Returns the number of sentence vertices in the graph.

        Returns:
            int: Number of vertices.
        """
        return len(self._vertices)

    def __str__(self) -> str:
        """
        Returns a short description of the graph.

        Returns:
            str: Description of the graph.
        """
        return f"TextGraph(vertices={len(self._vertices)})"

    def _add_edge(self, vertex1: Sentence, vertex2: Sentence) -> None:
        """
        Adds an edge between two vertices in the graph.

        Args:
            vertex1 (Sentence): First vertex.
            vertex2 (Sentence): Second vertex.
        """
        if not (
            isinstance(vertex1, Sentence)
            and isinstance(vertex2, Sentence)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        if vertex1 == vertex2:
            raise TextGraphError("You can't add self-loops")

        if vertex1 not in self._vertices:
            self._add_vertex(vertex1)
        if vertex2 not in self._vertices:
            self._add_vertex(vertex2)

        ind1 = self._vertices.index(vertex1)
        ind2 = self._vertices.index(vertex2)
        jsi = calculate_similarity(vertex1.get_encoded(), vertex2.get_encoded())
        self._matrix[ind1][ind2] = jsi
        self._matrix[ind2][ind1] = jsi

    def _add_vertex(self, vertex: Sentence) -> None:
        """
        Adds a vertex and extends the matrix without computing similarity scores.

        Args:
            vertex (Sentence): Vertex to add to the graph.
        """
        if not isinstance(vertex, Sentence):
            raise IncorrectArgumentError("Incorrect input value")

        if vertex in self._vertices:
            return

        self._vertices.append(vertex)
        for row in self._matrix:
            row.append(0.0)

        new_row = [0.0] * (len(self._vertices) - 1) + [1.0]
        self._matrix.append(new_row)

    def build(self, sentences: Sequence[Sentence]) -> None:
        """
        Builds the graph from preprocessed and encoded sentences.

        Args:
            sentences (Sequence[Sentence]): Sequence of sentences to add.
        """
        if not(
            isinstance(sentences, Sequence)
            and sentences
            and all(isinstance(sentence, Sentence) for sentence in sentences)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        for sentence in sentences:
            self._add_vertex(sentence)

        for i, sentence1 in enumerate(sentences):
            for sentence2 in sentences[i + 1:]:
                if sentence1 != sentence2:
                    self._add_edge(sentence1, sentence2)

    def calculate_inout_score(self, vertex: Sentence) -> int:
        """
        Calculates the number of vertices similar to the specified vertex.

        Args:
            vertex (Sentence): Vertex whose similar vertices should be counted.

        Returns:
            int: Number of similar vertices.
        """
        if not isinstance(vertex, Sentence):
            raise IncorrectArgumentError("Incorrect input value")

        if vertex not in self._vertices:
            raise TextGraphError("Vertex not in graph")

        vertex_i = self._vertices.index(vertex)

        return sum(
            ind != vertex_i and jsi > 0.0
            for ind, jsi in enumerate(self._matrix[vertex_i])
        )

    def get_vertices(self) -> tuple[Sentence, ...]:
        """
        Returns all vertices present in the graph.

        Returns:
            tuple[Sentence, ...]: Sequence of vertices in the graph.
        """
        return tuple(self._vertices)

    def get_similarity_score(self, vertex1: Sentence, vertex2: Sentence) -> float:
        """
        Returns the similarity score between two vertices.

        Args:
            vertex1 (Sentence): First vertex.
            vertex2 (Sentence): Second vertex.

        Returns:
            float: Similarity score between the two vertices.
        """
        if not(
            isinstance(vertex1, Sentence)
            and isinstance(vertex2, Sentence)
        ):
            raise IncorrectArgumentError("Incorrect input value")

        if vertex1 not in self._vertices or vertex2 not in self._vertices:
            raise TextGraphError("Vertex1 or vertex2 not in matrix")

        ind1 = self._vertices.index(vertex1)
        ind2 = self._vertices.index(vertex2)
        return self._matrix[ind1][ind2]

    def get_top_n_sentences(self, n: int) -> tuple[Sentence, ...]:
        """
        Returns the top n sentences with the highest sum of similarity scores.

        Args:
            n (int): Number of top sentences to return.

        Returns:
            tuple[Sentence, ...]: Top n sentences with the highest similarity score sum.
        """
        if not(isinstance(n, int) and  n > 0):
            raise IncorrectArgumentError("Incorrect input value")

        if not self._vertices:
            raise TextGraphError("Graph is empty")

        summarized = sorted(
            ((sum(row), i) for i, row in enumerate(self._matrix)),
            reverse=True,
        )

        return tuple(self._vertices[index] for _, index in summarized[:n])

class NaiveSummarizer:
    """
    Naive graph summarizer and shared interface for graph-based algorithms.

    Attributes:
        _graph (TextGraph): Graph of sentence vertices and their relations.
    """

    def __init__(self, graph: TextGraph) -> None:
        """
        Initializes a graph summarizer with a similarity graph.

        Args:
            graph (TextGraph): Built graph of encoded sentences.
        """
        if not isinstance(graph, TextGraph):
            raise IncorrectArgumentError("Incorrect input value")

        self._graph = graph

    def __str__(self) -> str:
        """
        Returns a string representation of the summarizer.

        Returns:
            str: String representation of the summarizer.
        """
        return f"NaiveSummarizer(graph={self._graph})"

    def _get_top_n_sentences(self, n: int) -> tuple[Sentence, ...]:
        """
        Returns the top n sentences with the highest significance scores.

        Args:
            n (int): Number of top sentences to return.

        Returns:
            tuple[Sentence, ...]: Top n sentences with the highest significance scores.
        """
        if not(isinstance(n, int) and n > 0):
            raise IncorrectArgumentError("Incorrect input value")

        return self._graph.get_top_n_sentences(n)

    def summarize(self, n_sentences: int) -> str:
        """
        Returns a summary from the current sentence scores.

        Args:
            n_sentences (int): Number of sentences to include.

        Returns:
            str: Selected sentences in source order.
        """
        if not isinstance(n_sentences, int):
            raise IncorrectArgumentError("Incorrect input value")

        top_sentences = self._get_top_n_sentences(n_sentences)
        sorted_sentences = sorted(
            top_sentences,
            key=lambda sentence: sentence.get_position()
        )

        return "\n".join(
            sentence.get_text()
            for sentence in sorted_sentences
        )

class TextRankSummarizer(NaiveSummarizer):
    """
    TextRank algorithm for text summarization.

    Attributes:
        _damping_factor (float): Damping factor for score calculation.
        _convergence_threshold (float): Threshold for convergence of scores.
        _max_iter (int): Maximum number of iterations for score calculation.
        _scores (dict[Sentence, float]): Significance scores for each vertex.
    """

    def __init__(self, graph: TextGraph) -> None:
        """
        Initializes a TextRank summarizer with a similarity graph.

        Args:
            graph (TextGraph): Built graph of encoded sentences.
        """
        super().__init__(graph)
        self._damping_factor = 0.85
        self._convergence_threshold = 0.0001
        self._max_iter = 50
        self._scores = {}

    def __len__(self) -> int:
        """
        Returns the number of vertices in the graph.

        Returns:
            int: Number of vertices in the graph.
        """
        return len(self._scores)

    def __str__(self) -> str:
        """
        Returns a string representation of the TextRank summarizer.

        Returns:
            str: String representation of the TextRank summarizer.
        """
        return (
            f"TextRankSummarizer("
            f"graph={self._graph}, "
            f"damping_factor={self._damping_factor}, "
            f"convergence_threshold={self._convergence_threshold}, "
            f"max_iter={self._max_iter})"
        )

    def _get_top_n_sentences(self, n: int) -> tuple[Sentence, ...]:
        """
        Returns the top n sentences with the highest significance scores.

        Args:
            n (int): Number of top sentences to return.

        Returns:
            tuple[Sentence, ...]: Top n sentences with the highest significance scores.
        """
        if not isinstance(n, int) or n <= 0:
            raise IncorrectArgumentError

        sorted_sentences = sorted(
            self._scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return tuple(
            sentence for sentence, _ in sorted_sentences[:n]
        )

    def _update_vertex_score(
        self,
        vertex: Sentence,
        incidental_vertices: Sequence[Sentence],
        current_scores: dict[Sentence, float],
    ) -> None:
        """
        Updates a vertex significance score using the TextRank formula.

        Args:
            vertex (Sentence): Sentence whose score should be updated.
            incidental_vertices (Sequence[Sentence]): Vertices related to the sentence.
            current_scores (dict[Sentence, float]): Current scores of all vertices.
        """
        if not(
            isinstance(vertex, Sentence)
            and isinstance(incidental_vertices, Sequence)
            and all(
                isinstance(incidental_vertex, Sentence)
                for incidental_vertex in incidental_vertices)
        ):
            raise IncorrectArgumentError

        if not(
            isinstance(current_scores, dict)
            and current_scores
            and all(
                isinstance(key, Sentence)
                and isinstance(value, float)
                for key, value in current_scores.items())
        ):
            raise IncorrectArgumentError

        score = 0.0

        for incidental_vertex in incidental_vertices:
            inout_score = self._graph.calculate_inout_score(incidental_vertex)

            if inout_score > 0.0:
                score += current_scores[incidental_vertex]/ inout_score

        new_score = (1 - self._damping_factor) + self._damping_factor * score
        self._scores[vertex] = new_score

    def train(self) -> None:
        """
        Iteratively calculates significance scores for all vertices until convergence.
        """
        vertices = self._graph.get_vertices()
        self._scores.update({vertex: 1.0 for vertex in vertices})

        for _ in range(self._max_iter):
            prev_score = self._scores.copy()
            for vertex1 in vertices:
                incidental_vertices = [
                    vertex2
                    for vertex2 in vertices
                    if vertex1 != vertex2
                    and self._graph.get_similarity_score(vertex1, vertex2) != 0.0
                ]
                self._update_vertex_score(vertex1, incidental_vertices, prev_score)
            difference = sum(
                abs(self._scores[vertex] - prev_score[vertex])
                for vertex in vertices
            )
            if difference <= self._convergence_threshold:
                break
