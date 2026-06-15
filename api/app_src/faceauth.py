import pickle
import face_recognition
import db
from io import BytesIO

def get_face_at_ID(ID: str) -> list:
    '''
    Returns the embedding of a face associated with the provided user ID
    :param ID: ID of a user
    :return: a list of size 1 containing the encoding of a face associated with the provided user ID
    '''
    face = db.get_user(ID)

    if face is None:
        raise LookupError(f"No User with ID {ID} found")

    a_user = pickle.loads(bytes(face[0]))

    return [a_user.face_encoding]


def extract_embedding_of(image):
    '''
    Returns a list of size 1, representing the encoding of a provided face
    :param image: a file representing the image of a face
    :return: the encoding/embedding of the image
    '''
    try:
        image = face_recognition.load_image_file(BytesIO(image))
    except FileNotFoundError:
        raise ValueError("Image file not provided")
    except TypeError:
        raise ValueError("Invalid image file or object")

    encoding = face_recognition.face_encodings(image)

    if len(encoding) == 0:
        raise ValueError("Face not found in image")
    elif len(encoding) > 1:
        raise ValueError("Multiple faces in image")

    return encoding[0]

def match_faces(known: list, unknown):
    '''
    Compares the encoding of two faces to determine if they match/are the same person.
    Returns true if matching and false otherwise
    :param known: a list of stored face encodings. Should be of size 1
    :param unknown: the encoding of the unauthenticated face
    :return: True if faces matched. False otherwise
    '''
    if len(known) != 1:
        raise ValueError

    result = face_recognition.compare_faces(known, unknown, 0.6)

    return result[0]

