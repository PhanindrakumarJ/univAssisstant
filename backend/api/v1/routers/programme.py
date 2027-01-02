from fastapi import APIRouter

router = APIRouter(
    tags=["Programmes"],
    # Tags are used to represent module wise in swaggger/docs view
    prefix="/programmes"
)

@router.get("/")
def get_programmes():
    return{
        "message":" Programme endpoint working"
    }

# Below is an example without prefix needed in the router(APIRouter)
# @router.get("/programmes")
# def get_programmes():
#     return {"message":"Programme endpoint working"}
