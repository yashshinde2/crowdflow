"""Perception abstraction for camera/observation data."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Optional
import random


@dataclass
class Detection:
    """Person detection from camera."""
    x: float
    y: float
    confidence: float


@dataclass
class ObservationResult:
    """Result of perception on an image."""
    people_count: int
    density: float
    detections: List[Detection]
    confidence: float
    zone_id: Optional[str] = None


class PerceptionProvider(ABC):
    """Abstract base for perception providers."""

    @abstractmethod
    async def observe(self, image_data: bytes, zone_id: Optional[str] = None) -> ObservationResult:
        """Observe image and return detection results."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available."""
        pass


class MockPerceptionProvider(PerceptionProvider):
    """Mock perception provider for testing without GPU."""

    def __init__(self):
        """Initialize mock provider."""
        self.available = True

    async def observe(
        self,
        image_data: bytes,
        zone_id: Optional[str] = None,
    ) -> ObservationResult:
        """Generate simulated observation."""
        # Simulate varying crowd sizes
        people_count = random.randint(100, 1500)
        density = random.uniform(0.5, 5.0)
        confidence = random.uniform(0.7, 0.99)
        
        # Generate mock detections
        detections = []
        for _ in range(min(people_count // 10, 50)):  # Sample of detections
            detections.append(
                Detection(
                    x=random.uniform(0, 1),
                    y=random.uniform(0, 1),
                    confidence=random.uniform(0.5, 0.99),
                )
            )
        
        return ObservationResult(
            people_count=people_count,
            density=density,
            detections=detections,
            confidence=confidence,
            zone_id=zone_id,
        )

    def is_available(self) -> bool:
        """Mock provider always available."""
        return True


class HuggingFacePerceptionProvider(PerceptionProvider):
    """Hugging Face-based perception provider using DETR."""

    def __init__(self, model_id: str = "facebook/detr-resnet50", device: str = "cpu"):
        """Initialize HF perception provider."""
        self.model_id = model_id
        self.device = device
        self.available = False
        self.model = None
        self.processor = None
        self._initialize()

    def _initialize(self) -> None:
        """Try to initialize Hugging Face model."""
        try:
            from transformers import DetrImageProcessor, DetrForObjectDetection
            from PIL import Image
            import torch

            # Load model and processor
            self.processor = DetrImageProcessor.from_pretrained(self.model_id)
            self.model = DetrForObjectDetection.from_pretrained(self.model_id)
            self.model = self.model.to(self.device)
            self.model.eval()
            
            self.torch = torch
            self.Image = Image
            self.available = True
        except Exception as e:
            print(f"Warning: Could not initialize HF perception: {e}")
            print("Falling back to mock perception")
            self.available = False

    async def observe(
        self,
        image_data: bytes,
        zone_id: Optional[str] = None,
    ) -> ObservationResult:
        """Observe image using Hugging Face model."""
        if not self.available:
            # Fallback to mock
            mock = MockPerceptionProvider()
            return await mock.observe(image_data, zone_id)
        
        try:
            from PIL import Image
            import io

            # Load image
            image = Image.open(io.BytesIO(image_data))
            
            # Process image
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with self.torch.no_grad():
                outputs = self.model(**inputs)
            
            # Process outputs
            target_sizes = self.torch.tensor([image.size[::-1]])
            results = self.processor.post_process_object_detection(
                outputs,
                target_sizes=target_sizes,
                threshold=0.5,
            )
            
            # Count detections (people class ID for COCO is 0)
            detections = []
            people_count = 0
            
            for result in results:
                labels = result["labels"]
                scores = result["scores"]
                boxes = result["boxes"]
                
                for label, score, box in zip(labels, scores, boxes):
                    if label == 0:  # Person class
                        people_count += 1
                        # Normalize box to 0-1 range
                        x = (box[0] + box[2]) / (2 * image.width)
                        y = (box[1] + box[3]) / (2 * image.height)
                        detections.append(
                            Detection(x=x, y=y, confidence=float(score))
                        )
            
            # Calculate density (people per visible area, rough estimate)
            density = people_count / 100.0  # Normalize to reasonable scale
            
            return ObservationResult(
                people_count=people_count,
                density=min(density, 10.0),
                detections=detections[:50],  # Limit to 50
                confidence=min(0.99, 0.7 + (len(detections) / 100)),
                zone_id=zone_id,
            )
        except Exception as e:
            print(f"Error in HF perception: {e}")
            # Fallback to mock
            mock = MockPerceptionProvider()
            return await mock.observe(image_data, zone_id)

    def is_available(self) -> bool:
        """Check if provider is available."""
        return self.available
