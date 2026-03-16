from pydantic import BaseModel, Field, field_validator


class TripDetails(BaseModel):
    arrive_city: str = Field(description="Arrive city")
    departure_city: str = Field(description="Departure city")
    departure_city_code: str = Field(description="Departure city IATA code")
    arrive_city_code: str = Field(description="Arrival city IATA code")
    outbound_date: str = Field(description="Departure date in YYYY-MM-DD format")
    return_date: str = Field(description="Return date in YYYY-MM-DD format")
    budget_type: str = Field(description="Budget type, e.g. budget, mid-range, luxury")

    @field_validator("departure_city_code", "arrive_city_code")
    @classmethod
    def validate_city_code_format(cls, value: str) -> str:
        if len(value) != 3:
            raise ValueError(
                f"City code must be 3 characters long, got '{value}' (length {len(value)})."
            )
        if not value.isupper():
            raise ValueError(f"City code must be uppercase, got '{value}'.")
        return value

