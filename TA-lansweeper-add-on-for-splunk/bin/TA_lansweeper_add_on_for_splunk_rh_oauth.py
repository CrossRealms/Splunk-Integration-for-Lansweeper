
import import_declare_test
"""
This module will be used to get oauth token from auth code
"""

import ta_lansweeper_utils as utils
import requests
import splunk.admin as admin
from solnlib import log


log.Logs.set_context()
logger = log.Logs().get_logger('ta_lansweeper_rh_oauth')

"""
REST Endpoint of getting token by OAuth2 in Splunk Add-on UI Framework.
"""
class ta_lansweeper_add_on_for_splunk_rh_oauth2_token(admin.MConfigHandler):
    """
    This method checks which action is getting called and what parameters are required for the request.
    """
    def setup(self):
        if self.requestedAction == admin.ACTION_EDIT:
            # Add required args in supported args
            for arg in ('url', 'method',
                        'grant_type', 'code',
                        'client_id', 'client_secret',
                        'redirect_uri'):
                self.supportedArgs.addReqArg(arg)
        return

    """
    This handler is to get access token from the auth code received
    It takes 'url', 'method', 'grant_type', 'code', 'client_id', 'client_secret', 'redirect_uri' as caller args and
    Returns the confInfo dict object in response.
    """

    def handleEdit(self, confInfo):

        try:
            logger.debug("In OAuth rest handler to get access token")
            # Get args parameters from the request. Commented this line and keeping hard-coded url
            # url = self.callerArgs.data['url'][0]
            url = 'https://api.lansweeper.com/api/integrations/oauth/token'
            logger.debug("oAUth url %s", url)

            proxy_info = utils.get_proxy_settings(self.getSessionKey(), logger)

            method = self.callerArgs.data['method'][0]
            # Create payload from the arguments received
            payload = {
                'grant_type': self.callerArgs.data['grant_type'][0],
                'code': self.callerArgs.data['code'][0],
                'client_id': self.callerArgs.data['client_id'][0],
                'client_secret': self.callerArgs.data['client_secret'][0],
                'redirect_uri': self.callerArgs.data['redirect_uri'][0],
            }
            session_key = self.getSessionKey()
            headers = {"Content-Type": "application/x-www-form-urlencoded",
                       'x-ls-integration-id': utils.HEADER_X_LS_INTEGRATION_ID,
                       'x-ls-integration-version': utils.get_conf_stanza(session_key, 'app', 'launcher')[0]["content"]["version"] }

            response = requests.post(url=url, data=payload, headers=headers, proxies=proxy_info)

            content = response.json()

            # Check for any errors in response. If no error then add the content values in confInfo
            if response.status_code == 200:
                for key, val in content.items():
                    confInfo['token'][key] = val
            else:
                # Else add the error message in the confinfo
                confInfo['token']['error'] = response.text
            logger.info(
                "Exiting OAuth rest handler after getting access token with response %s", response.status_code)
        except Exception as exc:
            logger.exception(
                "Error occurred while getting accesstoken using auth code")
            raise


if __name__ == "__main__":
    admin.init(ta_lansweeper_add_on_for_splunk_rh_oauth2_token, admin.CONTEXT_APP_AND_USER)
