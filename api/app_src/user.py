class User:
    '''
    :param face_bytes: the bytes that make a face image
    :param face_encoding: the encoding of a face image, for biometric authentication
    '''
    def __init__(self, face_bytes, face_encoding):
        self.face_bytes = face_bytes
        self.face_encoding = face_encoding


