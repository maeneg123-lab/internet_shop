from cdek import CdekClient
from cdek.apps.location.filters import CityFilter
from cdek.apps.models.contact import Contact
from cdek.apps.models.item import Item
from cdek.apps.models.location import OrderLocation
from cdek.apps.models.package import Package
from cdek.apps.order.requests import OrderRequest
from cdek.apps.tariff.requests import TariffListRequest

client = CdekClient("TEST")


def search_city(city):
    cities = client.location.city(CityFilter(name=city))
    result = []
    for city in cities:
        result.append({"Name":city.full_name, "Code": city.code, "Ccode":city.country_code})
        print(city.full_name, city.code, city.country_code)
    return result

def destanation(city1, city2):
    origin = client.location.city(CityFilter(name=city1))[0]
    destination = client.location.city(CityFilter(name=city2))[0]
    request = TariffListRequest()
    request.set_city_codes(origin.code, destination.code)
    request.set_package_weight(2000)

    result = []

    for tariff in client.tariff.calc_list(request).get_codes():
        if tariff.tariff_name == "Посылка склад-склад":
            result.append({"Code":tariff.tariff_code, "Name":tariff.tariff_name, "Sum":tariff.delivery_sum, "Min":tariff.period_min, "Max":tariff.period_max})
            print(
                tariff.tariff_code,
                tariff.tariff_name,
                tariff.delivery_sum,
                tariff.period_min,
                tariff.period_max,
            )
    return result

def order(destination_name, weight, name, cost, amount, address):
    destination = client.location.city(CityFilter(name=destination_name))[0]
    origin = client.location.city(CityFilter(name="Рязань"))[0]
    quote = TariffListRequest()
    quote.set_city_codes(origin.code, destination.code)
    quote.set_package_weight(2000)
    tariff_code = client.tariff.calc_list(quote).get_codes()[0].tariff_code

    order = OrderRequest(
        number="TEST-ORDER-001",
        tariff_code=tariff_code,
        from_location=OrderLocation(code=origin.code, address="ул. Ленина, д. 1"),
        to_location=OrderLocation(code=destination.code, address=address),
        sender=Contact(name="Отправитель", phones=[{"number": "+79991234567"}]),
        recipient=Contact(name="Получатель", phones=[{"number": "+79997654321"}]),
        packages=[
            Package(
                number="PACK-001",
                weight=2000,
                items=[
                    Item(
                        name=name,
                        ware_key="SKU-001",
                        payment={"value": 0},
                        weight=weight,
                        cost=cost,
                        amount=amount,
                    )
                ],
            )
        ],
    )

    print(client.order.create(order).get_entry_uuid())
    return client.order.create(order).get_entry_uuid()

order("Москва", 500, "тест", 1000, 1, "ул. Большая Якиманка, 32")