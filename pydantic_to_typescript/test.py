from api.schemas import PostRequest, PostResponse


request = {
    "userId": 1, 
    "title": "Example", 
    "content": "This is an example post",
}


valid = PostRequest.model_validate(request)
print(valid.user_id)

# ==================================================================================
response = {
    "id": 1,
    "user_id": 1,
    "title": "Example",
    "content": "This is an example post",
}


valid = PostResponse.model_validate(response)
print(valid)
