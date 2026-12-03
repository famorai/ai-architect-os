class LLMGatewayError(RuntimeError):
    """Base class for normalized gateway errors."""


class ModelConfigurationError(LLMGatewayError):
    pass


class ProviderAuthenticationError(LLMGatewayError):
    pass


class ProviderRateLimitError(LLMGatewayError):
    pass


class ProviderTimeoutError(LLMGatewayError):
    pass


class ProviderUnavailableError(LLMGatewayError):
    pass


class ProviderRequestError(LLMGatewayError):
    pass
