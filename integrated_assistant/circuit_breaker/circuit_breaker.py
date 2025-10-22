"""
Circuit Breaker for Integrated Assistant
Simplified version based on the secure embeddings implementation
"""

import logging
import time
from typing import Callable, Any
from enum import Enum

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CircuitState(Enum):
    CLOSED = 1
    OPEN = 2
    HALF_OPEN = 3

class CircuitBreakerOpenException(Exception):
    """Exception raised when the circuit breaker is open."""
    pass

class CircuitBreaker:
    """Simple circuit breaker implementation."""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Call a function through the circuit breaker."""
        if self.state == CircuitState.OPEN:
            if self.last_failure_time and time.time() - self.last_failure_time >= self.timeout:
                # Timeout expired, move to half-open state
                self.state = CircuitState.HALF_OPEN
            else:
                # Circuit is still open, raise exception
                raise CircuitBreakerOpenException("Circuit breaker is open")
        
        try:
            result = func(*args, **kwargs)
            # Success, reset failure count and close circuit
            self.failure_count = 0
            self.state = CircuitState.CLOSED
            return result
        except Exception as e:
            # Failure, increment failure count
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            # Check if we should open the circuit
            if self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN
                logger.warning(f"Circuit breaker opened after {self.failure_count} failures")
            
            raise e

# Global exception class (needed for imports)
CircuitBreakerOpenException = CircuitBreakerOpenException