import logging
import os
from flask import request, g
import time

# Define SUCCESS level
SUCCESS_LEVEL_NUM = 25
logging.addLevelName(SUCCESS_LEVEL_NUM, "SUCCESS")

def success(self, message, *args, **kws):
    if self.isEnabledFor(SUCCESS_LEVEL_NUM):
        self._log(SUCCESS_LEVEL_NUM, message, args, **kws)

logging.Logger.success = success

class RequestFormatter(logging.Formatter):
    def format(self, record):
        return super().format(record)

def setup_logger(app):
    log_file = os.path.join(app.root_path, '..', '.logs.txt')
    
    # Ensure the file exists
    if not os.path.exists(log_file):
        with open(log_file, 'w') as f:
            pass

    # Check if handler already exists to avoid double logging on reloads
    root_logger = logging.getLogger()
    if any(isinstance(h, logging.FileHandler) and h.baseFilename.endswith('.logs.txt') for h in root_logger.handlers):
        return

    handler = logging.FileHandler(log_file)
    # Format: 2023-07-17 15:21:16.586 | DEBUG | __main__:<module>:4 - Processing data...
    formatter = logging.Formatter(
        '%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    # Add handler to root logger to catch all logs
    root_logger.addHandler(handler)
    root_logger.setLevel(logging.INFO)
    
    # Configure app logger
    app.logger.setLevel(logging.DEBUG)
    # Ensure propagation to root logger
    app.logger.propagate = True 

    @app.before_request
    def log_request_info():
        g.start_time = time.time()
        app.logger.info(f"Request: {request.method} {request.path} from {request.remote_addr}")

    @app.after_request
    def log_response_info(response):
        if hasattr(g, 'start_time'):
            duration = time.time() - g.start_time
            status_code = response.status_code
            if 200 <= status_code < 300:
                app.logger.success(f"Response: {request.method} {request.path} - Status: {status_code} - Duration: {duration:.4f}s")
            elif status_code >= 400:
                app.logger.error(f"Response: {request.method} {request.path} - Status: {status_code} - Duration: {duration:.4f}s")
            else:
                app.logger.info(f"Response: {request.method} {request.path} - Status: {status_code} - Duration: {duration:.4f}s")
        return response
            
