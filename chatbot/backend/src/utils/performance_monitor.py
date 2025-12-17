"""
Performance monitoring utilities for the RAG Chatbot API
"""
import time
import functools
from typing import Callable, Any
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)

# Performance thresholds
RESPONSE_TIME_THRESHOLD = 2000  # 2 seconds in milliseconds
DATABASE_QUERY_THRESHOLD = 500  # 500ms for database queries
API_CALL_THRESHOLD = 1000  # 1 second for external API calls


class PerformanceMonitor:
    """
    A class to monitor and log performance metrics
    """

    def __init__(self):
        self.metrics = {}

    @contextmanager
    def monitor_time(self, operation_name: str):
        """
        Context manager to monitor execution time of operations
        """
        start_time = time.time()
        try:
            yield
        finally:
            end_time = time.time()
            execution_time_ms = (end_time - start_time) * 1000

            # Log performance metrics
            if execution_time_ms > RESPONSE_TIME_THRESHOLD:
                logger.warning(
                    f"Performance alert: {operation_name} took {execution_time_ms:.2f}ms "
                    f"(threshold: {RESPONSE_TIME_THRESHOLD}ms)"
                )
            else:
                logger.info(f"{operation_name} completed in {execution_time_ms:.2f}ms")

            # Store metrics for potential analysis
            if operation_name not in self.metrics:
                self.metrics[operation_name] = []
            self.metrics[operation_name].append(execution_time_ms)

    def time_function(self, operation_name: str = None):
        """
        Decorator to time function execution
        """
        def decorator(func: Callable) -> Callable:
            nonlocal operation_name
            if operation_name is None:
                operation_name = func.__name__

            @functools.wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                with self.monitor_time(operation_name):
                    return func(*args, **kwargs)
            return wrapper
        return decorator

    def get_average_time(self, operation_name: str) -> float:
        """
        Get average execution time for an operation
        """
        if operation_name in self.metrics and self.metrics[operation_name]:
            times = self.metrics[operation_name]
            return sum(times) / len(times)
        return 0.0

    def get_slowest_time(self, operation_name: str) -> float:
        """
        Get slowest execution time for an operation
        """
        if operation_name in self.metrics and self.metrics[operation_name]:
            return max(self.metrics[operation_name])
        return 0.0

    def get_metrics_summary(self) -> dict:
        """
        Get a summary of all performance metrics
        """
        summary = {}
        for operation, times in self.metrics.items():
            if times:
                summary[operation] = {
                    'count': len(times),
                    'average': sum(times) / len(times),
                    'min': min(times),
                    'max': max(times),
                    'slow_calls': len([t for t in times if t > RESPONSE_TIME_THRESHOLD])
                }
        return summary


# Global performance monitor instance
perf_monitor = PerformanceMonitor()


def monitor_performance(operation_name: str = None):
    """
    Decorator to monitor performance of functions
    """
    return perf_monitor.time_function(operation_name)


# Performance optimization utilities
def optimize_database_query(query_func: Callable) -> Callable:
    """
    Decorator to add performance monitoring to database queries
    """
    @functools.wraps(query_func)
    def wrapper(*args, **kwargs):
        with perf_monitor.monitor_time(f"DB Query: {query_func.__name__}"):
            result = query_func(*args, **kwargs)
            return result
    return wrapper


def optimize_external_api_call(api_func: Callable) -> Callable:
    """
    Decorator to add performance monitoring to external API calls
    """
    @functools.wraps(api_func)
    def wrapper(*args, **kwargs):
        with perf_monitor.monitor_time(f"External API: {api_func.__name__}"):
            result = api_func(*args, **kwargs)
            return result
    return wrapper


def log_performance_metrics():
    """
    Log performance metrics summary
    """
    summary = perf_monitor.get_metrics_summary()
    if summary:
        logger.info("Performance Metrics Summary:")
        for operation, metrics in summary.items():
            logger.info(
                f"  {operation}: avg={metrics['average']:.2f}ms, "
                f"max={metrics['max']:.2f}ms, count={metrics['count']}, "
                f"slow_calls={metrics['slow_calls']}"
            )


# Context managers for specific performance monitoring
@contextmanager
def monitor_db_operation(operation_name: str):
    """
    Context manager for monitoring database operations
    """
    with perf_monitor.monitor_time(f"DB: {operation_name}"):
        yield


@contextmanager
def monitor_external_call(service_name: str):
    """
    Context manager for monitoring external service calls
    """
    with perf_monitor.monitor_time(f"External: {service_name}"):
        yield


@contextmanager
def monitor_rag_operation(operation_name: str):
    """
    Context manager for monitoring RAG-specific operations
    """
    with perf_monitor.monitor_time(f"RAG: {operation_name}"):
        yield


# Performance optimization suggestions
PERFORMANCE_OPTIMIZATIONS = {
    "caching": "Implement caching for frequently accessed data",
    "connection_pooling": "Ensure proper database and API connection pooling",
    "async_processing": "Consider async processing for I/O bound operations",
    "query_optimization": "Optimize database queries with proper indexing",
    "embedding_caching": "Cache embeddings for repeated content",
    "response_caching": "Cache responses for identical queries",
    "chunk_size_optimization": "Optimize content chunk size for vector search",
    "parallel_processing": "Use parallel processing where appropriate"
}


def get_performance_recommendations() -> list:
    """
    Get list of performance optimization recommendations
    """
    return list(OPERFORMANCE_OPTIMIZATIONS.values())


# Example usage:
# @monitor_performance("expensive_operation")
# def my_function():
#     # Your code here
#     pass