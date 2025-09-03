import time
import logging

# you can also log to console or file using Django's logging
logger = logging.getLogger(__name__)


class ExecutionTimeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # start timer
        start_time = time.time()

        # process request and get response
        response = self.get_response(request)

        # end timer
        duration = time.time() - start_time

        # or just print
        print(f"[PERFORMANCE] {request.method} {request.path} took {duration:.2f}s")

        return response
