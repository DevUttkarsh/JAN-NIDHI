from app.integrations.state.common.base_ifms import BaseStateIFMSConnector


class GenericStateIFMSConnector(BaseStateIFMSConnector):
    state_code = "OTHER"
    connector_key = "other_states_ifms"
