class TranscodingError(Exception): pass
class ValidationError(TranscodingError): pass
class NotFoundError(TranscodingError): pass
class UnsupportedFormatError(TranscodingError): pass
class UnsupportedCodecError(TranscodingError): pass
class JobStateError(TranscodingError): pass
class StorageError(TranscodingError): pass
