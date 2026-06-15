# TODO: discuss making secret storage secure
# TODO: add more error handling, exception handling, and edge cases
import os, pickle, user, faceauth, db

from fastapi.security import APIKeyHeader
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI, UploadFile, HTTPException, Security, Depends, Request

API_KEY = os.getenv("API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key")

limiter = Limiter(key_func=lambda request: request.client.host)


app = FastAPI()

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


def verify_api_key(key: str = Security(api_key_header)):
    '''
    Handles usage of correct API key. Raises HTTPException if wrong key is used in requests.
    Is a dependency for all requests
    :param key: The key passed in the header of an API call
    :return: key passed in
    '''
    if key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return key


@app.post("/verify/{user_id}")
@limiter.limit("40/minute")
async def verify_face(request: Request, user_id: str, user_img: UploadFile, _=Depends(verify_api_key)):
    '''
    Authenticates user at a specified ID, using biometrics, against database
    :param user_id: ID of user to authenticate
    :param user_img: Uploaded image of user's face via HTML form data
    :return: Valid if user ID and image match. Invalid otherwise
    '''
    try:
        known = faceauth.get_face_at_ID(user_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    try:
        user_img = await user_img.read()
        unknown_user = faceauth.extract_embedding_of(user_img)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if faceauth.match_faces(known, unknown_user):
        return {"Status": "valid"}
    else:
        return {"Status": "invalid"}


@app.put("/register/{user_id}")
@limiter.limit("20/minute")
async def register_face(request: Request, user_id: str, user_img: UploadFile, _=Depends(verify_api_key)):
    '''
    Uploads a user to database
    :param user_id: ID of user
    :param user_img: Image of users face
    :return: "upload success" if upload was complete. Raises exception otherwise
    '''
    user_img = await user_img.read()
    try:
        new_user_encoding = faceauth.extract_embedding_of(user_img)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    new_user_image_bytes = user_img
    new_user = user.User(new_user_image_bytes, new_user_encoding)
    new_user_bytes = pickle.dumps(new_user)

    try:
        db.insert_user(new_user_bytes, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"Status": "upload success"}


@app.put("/update/{old_id}+{new_id}")
@limiter.limit("15/minute")
async def update_user(request: Request, old_id: str, new_id: str, new_img: UploadFile, _=Depends(verify_api_key)):
    '''
    Replaces a user at the specified ID's information with new ID and image
    :param old_id: User ID of user to update
    :param new_id: New ID to change to
    :param new_img: New image of users face to use
    :return: "change success" if completed. Raises exception otherwise
    '''
    new_img = await new_img.read()
    try:
        new_user_encoding = faceauth.extract_embedding_of(new_img)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    new_user_image_bytes = new_img
    new_user = user.User(new_user_image_bytes, new_user_encoding)
    new_user_bytes = pickle.dumps(new_user)

    try:
        db.update_user(old_id, new_id, new_user_bytes)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return {"Status": "change success"}


@app.delete("/remove/{id}")
@limiter.limit("10/minute")
async def delete_user(request: Request, id:str, _=Depends(verify_api_key)):
    '''
    Removes a user at the specified ID from the database
    :param id: ID of user to remove
    :return: "Deletion complete" if successfully removed. Raises exception otherwise
    '''
    try:
        status = db.delete_user(id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if status == True:
        return {"Status": "Deletion complete"}
    else:
        raise HTTPException(status_code=500, detail=f"Deletion of user {id} failed")


