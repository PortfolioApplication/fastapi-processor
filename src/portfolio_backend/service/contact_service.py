from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
)
from portfolio_backend.daos.contact_dao import ContactDAO
from portfolio_backend.persistence.schemas import (
    contactCreateSchema,
    contactUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class ContactService:
    def __init__(self, dao: ContactDAO):
        self.dao = dao

    def create_contact(self, user_id: int, payload: contactCreateSchema):
        contact = self.dao.createContact(user_id, payload)
        if contact is None:
            raise ResourceAlreadyExistsException("Contact already exists")
        return contact

    def get_contact(self, user_id: int):
        contact = self.dao.getContact(user_id)
        if contact is None:
            raise ResourceNotFoundException("Contact not found")
        return contact

    def update_contact(self, user_id: int, payload: contactUpdateSchema):
        reject_null_values(payload, ("email", "phone"))
        contact = self.dao.updateContact(user_id, payload)
        if contact is None:
            raise ResourceNotFoundException("Contact not found")
        return contact

    def delete_contact(self, user_id: int):
        contact = self.dao.deleteContact(user_id)
        if contact is None:
            raise ResourceNotFoundException("Contact not found")
        return contact
