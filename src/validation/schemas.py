
from datetime import datetime
from typing import Literal, Optional


from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress, field_validator


# ---------------------------------------------------------
# COMMON CONFIGURATION
# ---------------------------------------------------------

class BaseDNSEvent(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True
    )

    event_id: str = Field(min_length=1)
    timestamp: datetime
    source_line: int = Field(gt=0)

    @field_validator("timestamp")
    @classmethod
    def validate_timezone(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timestamp must include timezone information")
        return value


# ---------------------------------------------------------
# DNS QUERY EVENT SCHEMA
# ---------------------------------------------------------

class DNSQueryEvent(BaseDNSEvent):

    client_ip: IPvAnyAddress
    client_port: int = Field(ge=0, le=65535)

    query_name: str = Field(min_length=1)
    query_type: str = Field(min_length=1)
    query_flags: str = Field(min_length=1)

    dns_server_ip: IPvAnyAddress
    destination_ip: IPvAnyAddress

    log_source: str = Field(min_length=1)

    @field_validator("query_name")
    @classmethod
    def normalize_query_name(cls, value):
        return value.lower().rstrip(".")


# ---------------------------------------------------------
# SECURITY EVENT SCHEMA
# ---------------------------------------------------------

class SecurityEvent(BaseDNSEvent):

    event_type: Literal["RFC1918_RESPONSE"]

    client_ip: IPvAnyAddress
    client_port: int = Field(ge=0, le=65535)

    upstream_ip: Optional[IPvAnyAddress] = None

    raw_record: str = Field(min_length=1)


# ---------------------------------------------------------
# RESOLVER EVENT SCHEMA
# ---------------------------------------------------------

class ResolverEvent(BaseDNSEvent):

    event_type: Literal[
        "SERVFAIL",
        "REFUSED",
        "FORMERR",
        "DNS_FORMAT_ERROR",
        "CNAME_NAMESERVER",
        "LAME_SERVER",
        "RECURSION_DIAGNOSTIC"
    ]

    client_ip: Optional[IPvAnyAddress] = None
    client_port: Optional[int] = Field(
        default=None,
        ge=0,
        le=65535
    )

    upstream_ip: Optional[IPvAnyAddress] = None

    raw_record: str = Field(min_length=1)

    @field_validator("client_port")
    @classmethod
    def validate_client_port_dependency(cls, value, info):

        client_ip = info.data.get("client_ip")

        if value is not None and client_ip is None:
            raise ValueError(
                "Client IP is required when client port is provided"
            )

        return value
