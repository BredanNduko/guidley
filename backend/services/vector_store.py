import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:
    def __init__(
        self,
        dimension: int,
        index_path: str = "data/index.faiss",
        metadata_path: str = "data/metadata.json",
    ):
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.index = faiss.IndexFlatL2(dimension)
        self.metadata = []

        self.load()

    def add(
        self,
        embedding: list[float],
        metadata: dict,
    ):
        vector = np.array(
            [embedding],
            dtype="float32",
        )

        self.index.add(vector)
        self.metadata.append(metadata)

        self.save()

    def search(
        self,
        embedding: list[float],
        top_k: int = 3,
    ):
        if self.index.ntotal == 0:
            return []

        vector = np.array(
            [embedding],
            dtype="float32",
        )

        distances, indices = self.index.search(
            vector,
            min(top_k, self.index.ntotal),
        )

        results = []

        for distance, index in zip(
            distances[0],
            indices[0],
        ):
            results.append(
                {
                    "distance": float(distance),
                    "metadata": self.metadata[index],
                }
            )

        return results

    def remove_by_filename(self, filename: str):
        remaining = [
            item
            for item in self.metadata
            if item["filename"] != filename
        ]

        if len(remaining) == len(self.metadata):
            return

        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.metadata = []

        for item in remaining:
            vector = np.array(
                [item["embedding"]],
                dtype="float32",
            )

            self.index.add(vector)
            self.metadata.append(item)

        self.save()

    def clear(self):
        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.metadata = []

        self.save()

    def rebuild(self, records: list[dict]):
        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.metadata = []

        for record in records:
            vector = np.array(
                [record["embedding"]],
                dtype="float32",
            )

            self.index.add(vector)
            self.metadata.append(record)

        self.save()

    def save(self):
        faiss.write_index(
            self.index,
            str(self.index_path),
        )

        with open(
            self.metadata_path,
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                self.metadata,
                file,
                indent=2,
                ensure_ascii=False,
            )

    def load(self):
        if self.index_path.exists():
            self.index = faiss.read_index(
                str(self.index_path)
            )

        if self.metadata_path.exists():
            with open(
                self.metadata_path,
                "r",
                encoding="utf-8",
            ) as file:
                self.metadata = json.load(file)


vector_store = VectorStore(1536)