import requests
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

class AuthenticationError(Exception):
    pass

class Client:
    def __init__(self, host_addr, backend_addr) -> None:
        self.host_addr = host_addr
        self.backend_addr = backend_addr
        self.session = requests.Session()

    def log(self, prepped):
        method = prepped.method
        url = prepped.url
        body = prepped.body or ""
        headers = '\n'.join('{}: {}'.format(k, v) for k, v in prepped.headers.items())
        logging.info("{}/{}".format(method, url))
        logging.debug("body: {}".format(body))
        logging.debug("headers: {}".format(headers))

    def log_response(self, response):
        status_code = response.status_code
        reason = response.reason
        logging.info("response {}:{}".format(status_code, reason))

    def _make_request(self, endpoint, method, query_params=None, body=None):
        url = self.backend_addr + "/" + endpoint
        req = requests.Request(method, url, params=query_params, json=body)
        prepped = self.session.prepare_request(req)
        self.log(prepped)
        response = self.session.send(prepped)
        self.log_response(response)

        if response.status_code == requests.codes.ok:
            try:
                resp_json = response.json()
                return resp_json
            except ValueError:
                return response.text

        elif response.status_code == 401:
            logging.info("authentication unsuccessful!")
            try:
                resp_json = response.json()
                raise AuthenticationError(resp_json)
            except ValueError:
                raise

        elif response.status_code == 400:
            logging.info("recieved " + str(response.status_code) + " error")
            try:
                logging.debug("details" + str(response.json()))
            except ValueError:
                pass
