from app.integrations.state.common.base_ifms import BaseStateIFMSConnector


class BiharIFMSConnector(BaseStateIFMSConnector):
    state_code = "BR"
    connector_key = "bihar_ifms"
