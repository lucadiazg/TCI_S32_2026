from sqlmodel import Field, SQLModel


class CargaDemo(SQLModel, table=True):
    __tablename__ = "cargas_demo"

    clave: str = Field(primary_key=True)
