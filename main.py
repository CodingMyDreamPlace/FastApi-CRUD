from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()
users = []
current_id = 1


class User(BaseModel):
    name: str = Field(min_length=3)
    age: int = Field(gt = 0, lt= 120)
    city: Optional[str] = None

@app.post("/user")
def create_user(user: User):
    global current_id
    validate_unique_name(user.name)

    user_dict = user.model_dump()
    user_dict["id"] = current_id

    current_id += 1
    users.append(user_dict)

    return user_dict

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = find_user(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail =f"User with {user_id} is not found")
    return user

@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    user = find_user(user_id)

    if not user: 
        raise HTTPException(status_code=404, detail= f"User with {user_id} is not found")

    validate_delete(user)
    users.remove(user)
    return {"deleted": user}
    

def validate_unique_name(name: str):
    for existing_user in users: 
        if existing_user["name"] == name:
            raise HTTPException(status_code=400, detail="User already exist")

def find_user(user_id: int):
    for user in users: 
        if user["id"] ==user_id: 
            return user
    return None

def validate_delete(user: dict):
    if user["age"] <= 17: 
        raise HTTPException(status_code=400, detail="Cannot delete minor user")


@app.get("/users")
def get_users(min_age: Optional[int] = None):
    filtered_user = []
    for user in users: 
        if user["age"] >= min_age:
            filtered_user.append(user)
    
    return filtered_user
        

