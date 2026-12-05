from app.integrations.state.common.base_ifms import BaseStateIFMSConnector


class OdishaIFMSConnector(BaseStateIFMSConnector):
    state_code = "OD"
    connector_key = "odisha_ifms"
