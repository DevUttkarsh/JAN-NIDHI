from sqlalchemy.orm import Session

from app.integrations.base_connector import BaseConnector
from app.integrations.local.district.connector import DistrictPortalConnector
from app.integrations.local.municipality.connector import MunicipalPortalConnector
from app.integrations.local.panchayat.connector import EGramSwarajConnector
from app.integrations.national.data_gov.connector import DataGovInConnector
from app.integrations.national.paimana.connector import PAIMANAConnector
from app.integrations.national.pfms.connector import PFMSConnector
from app.integrations.state.bihar.connector import BiharIFMSConnector
from app.integrations.state.maharashtra.connector import MaharashtraIFMSConnector
from app.integrations.state.odisha.connector import OdishaIFMSConnector
from app.integrations.state.other_states.connector import GenericStateIFMSConnector
from app.models import ApiConnector, GovernmentSource

CONNECTOR_CLASSES: dict[str, type[BaseConnector]] = {
    "data_gov_in": DataGovInConnector,
    "pfms": PFMSConnector,
    "paimana": PAIMANAConnector,
    "odisha_ifms": OdishaIFMSConnector,
    "bihar_ifms": BiharIFMSConnector,
    "maharashtra_ifms": MaharashtraIFMSConnector,
    "other_states_ifms": GenericStateIFMSConnector,
    "egramswaraj": EGramSwarajConnector,
    "municipal_open_data": MunicipalPortalConnector,
    "district_portal": DistrictPortalConnector,
}


def get_connector_instance(
    db: Session, source: GovernmentSource, connector: ApiConnector | None = None
) -> BaseConnector:
    """Instantiate the registered connector class for a given source/connector."""
    key = connector.connector_key if connector else source.code.lower()
    cls = CONNECTOR_CLASSES.get(key, GenericStateIFMSConnector)
    return cls(db=db, source=source, connector=connector)
