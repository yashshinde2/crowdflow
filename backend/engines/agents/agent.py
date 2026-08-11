"""Crowd agent model for simulation."""

import uuid
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class BehaviorProfile(str, Enum):
    """Agent behavior profile."""
    NORMAL = "normal"
    FAST = "fast"
    SLOW = "slow"
    CROWD_AVERSE = "crowd_averse"
    GROUP = "group"


class AgentState(str, Enum):
    """Agent state during simulation."""
    SPAWNED = "spawned"
    MOVING = "moving"
    WAITING = "waiting"
    AT_DESTINATION = "at_destination"
    EXITED = "exited"


@dataclass
class Agent:
    """Represents an individual person in the simulation."""

    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    position: float = 0.0  # Position on current edge (0.0 to 1.0)
    current_node: str = ""  # Current node ID
    current_edge: Optional[str] = None  # Current edge ID
    destination: str = ""  # Target node ID
    
    # Movement
    speed: float = 1.3  # m/s - current speed
    preferred_speed: float = 1.3  # m/s - base speed
    
    # Route
    route: List[str] = field(default_factory=list)  # Path of node IDs
    route_index: int = 0  # Current index in route
    
    # Group
    group_id: Optional[str] = None
    
    # Behavior
    behavior: BehaviorProfile = BehaviorProfile.NORMAL
    
    # State
    state: AgentState = AgentState.SPAWNED
    active: bool = True
    
    # Statistics
    distance_traveled: float = 0.0
    time_waiting: float = 0.0
    
    def is_at_destination(self) -> bool:
        """Check if agent reached destination."""
        return self.current_node == self.destination

    def update_speed(self, congestion_factor: float) -> None:
        """Update speed based on congestion."""
        # congestion_factor: 1.0 = no congestion, 0.5 = 50% congestion, etc.
        self.speed = self.preferred_speed * max(congestion_factor, 0.1)

    def __repr__(self):
        return f"<Agent {self.id} at {self.current_node} → {self.destination}>"


@dataclass
class AgentGroup:
    """Represents a group of agents traveling together."""

    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    agent_ids: List[str] = field(default_factory=list)
    destination: str = ""
    behavior: BehaviorProfile = BehaviorProfile.GROUP
    
    def add_agent(self, agent_id: str) -> None:
        """Add agent to group."""
        if agent_id not in self.agent_ids:
            self.agent_ids.append(agent_id)

    def remove_agent(self, agent_id: str) -> None:
        """Remove agent from group."""
        if agent_id in self.agent_ids:
            self.agent_ids.remove(agent_id)

    def size(self) -> int:
        """Get group size."""
        return len(self.agent_ids)

    def __repr__(self):
        return f"<AgentGroup {self.id} with {self.size()} agents>"
