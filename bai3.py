from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field
from typing import Optional, Literal

app = FastAPI()

desks = [
    {
        "id": 1,
        "desk_number": "DSK-A-01",
        "zone": "Zone A - Quiet Space",
        "price_per_day": 150000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "desk_number": "DSK-B-02",
        "zone": "Zone B - Creative",
        "price_per_day": 200000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "desk_number": "DSK-C-03",
        "zone": "Zone C - Panoramic",
        "price_per_day": 250000.0,
        "status": "MAINTENANCE"
    }
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]


class Desk(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(gt=0)
    status: Literal["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]


class Booking(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: Literal["PENDING", "PAID", "CANCELLED"]


@app.post("/desks")
def create_desk(desk: Desk):

    for d in desks:
        if d["desk_number"] == desk.desk_number:
            raise HTTPException(status_code=400, detail="Desk number already exists")

    new_desk = desk.model_dump()
    new_desk["id"] = max([d["id"] for d in desks], default=0) + 1

    desks.append(new_desk)

    return new_desk


@app.get("/desks")
def get_desks(
    zone_keyword: Optional[str] = None,
    max_price: Optional[float] = None,
    status: Optional[str] = None
):

    result = desks

    if zone_keyword:
        result = [
            d for d in result
            if zone_keyword.lower() in d["zone"].lower()
        ]

    if max_price is not None:
        result = [
            d for d in result
            if d["price_per_day"] <= max_price
        ]

    if status:
        result = [
            d for d in result
            if d["status"] == status
        ]

    return result


@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):

    for d in desks:
        if d["id"] == desk_id:
            return d

    raise HTTPException(status_code=404, detail="Desk not found")


@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, data: Desk):

    for d in desks:

        if d["id"] == desk_id:

            for other in desks:
                if other["desk_number"] == data.desk_number and other["id"] != desk_id:
                    raise HTTPException(status_code=400, detail="Desk number already exists")

            d["desk_number"] = data.desk_number
            d["zone"] = data.zone
            d["price_per_day"] = data.price_per_day
            d["status"] = data.status

            return d

    raise HTTPException(status_code=404, detail="Desk not found")


@app.delete("/desks/{desk_id}", status_code=204)
def delete_desk(desk_id: int):

    for d in desks:
        if d["id"] == desk_id:
            desks.remove(d)
            return Response(status_code=204)

    raise HTTPException(status_code=404, detail="Desk not found")


@app.post("/bookings", status_code=201)
def create_booking(data: Booking):

    desk = None

    for d in desks:
        if d["id"] == data.desk_id:
            desk = d
            break

    if desk is None:
        raise HTTPException(status_code=404, detail="Desk not found")

    if desk["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Desk is not available")

    for booking in bookings:
        if (
            booking["desk_id"] == data.desk_id
            and booking["booking_date"] == data.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="Desk already booked on this date"
            )

    new_booking = data.model_dump()
    new_booking["id"] = max([b["id"] for b in bookings], default=0) + 1

    bookings.append(new_booking)

    return new_booking


@app.get("/bookings")
def get_bookings():
    return bookings