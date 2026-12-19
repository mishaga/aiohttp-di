# aiohttp-di

Dependency injection for [aiohttp](https://docs.aiohttp.org/) web servers.

Register your services, repositories and clients with `provide()` and receive them in `__init__` of class-based views
inherited from `InjectableView`. Dependencies of views and of services are found the same way: by annotations of their
`__init__`.

- views are ordinary `web.View` with one more base class, routes are registered in the usual way;
- there are no dependencies except for aiohttp;
- everything is typed.

**Python >= 3.13** is required.


## Installation

```bash
pip install aiohttp-di
```


## Quick start

```python
from aiohttp import web

from aiohttp_di import InjectableView, provide, validate_views


class UsersRepository:
    async def get_name(self, user_id: int) -> str:
        return f"User {user_id}"


class GreetingService:
    def __init__(self, users_repository: UsersRepository) -> None:
        self.__users_repository = users_repository

    async def greet(self, user_id: int) -> str:
        name = await self.__users_repository.get_name(user_id)
        return f"Hello, {name}!"


class GreetingView(InjectableView):
    def __init__(self, request: web.Request, greeting_service: GreetingService) -> None:
        super().__init__(request)
        self.__greeting_service = greeting_service

    async def get(self) -> web.Response:
        user_id = int(self.request.match_info["user_id"])
        return web.Response(text=await self.__greeting_service.greet(user_id))


def main() -> None:
    app = web.Application()
    app.add_routes([web.view(r"/users/{user_id:\d+}/greeting", GreetingView)])

    provide(app, GreetingService, factory=GreetingService)
    provide(app, UsersRepository, factory=UsersRepository)
    validate_views(app)

    web.run_app(app)


if __name__ == "__main__":
    main()
```

```bash
$ curl http://localhost:8080/users/1/greeting
Hello, User 1!
```


## How it works

- Every class has one instance per application, it is shared between all views and services.
- A view is created by aiohttp on every request as `View(request)`. `InjectableView` adds the dependencies to this call:
  they are looked up in the application of the view first, and then in the parent ones. The signature of `__init__` is
  inspected once per class.
- The first parameter of `__init__` of the view is always the request. If any argument besides it is passed explicitly,
  or the request is passed by its name, e.g. in tests, nothing is injected.
- Factories are called on the application startup, inside the running event loop. So it is safe to create objects which
  need the loop, e.g. `aiohttp.ClientSession`.
- Objects created by factories, and classes provided while the application runs, e.g. in its cleanup context, are
  forgotten on cleanup, even if the application fails to start. So the same application can be started again, e.g. in
  tests, and factories are called again.
- Classes can be provided in any order, but before the application starts.
- A parameter with a default value is optional: if its class is not provided, the default value is used. It works for
  views and for services.
- A parameter is injected by its exact annotation: `UsersRepository | None` is not the same as `UsersRepository`.
- Generic classes are provided together with their type arguments, e.g.
  `provide(app, Repository[User], factory=Repository[User])`, and `Repository[User]` is not the same as `Repository`.
- Classes which are injected have to be available at runtime. Do not import them only under `if TYPE_CHECKING`, even if
  a linter suggests so. Annotations which are never injected, i.e. the request of the view and return values of
  factories, may be imported only for type checkers.


## Checking views

Services are created on the application startup, so a missing dependency of a service does not let the application
start. Views are created only when they get requests. To check them in advance, call `validate_views()` for the root
application when all routes, sub-applications and dependencies are added:

```python
def create_app() -> web.Application:
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    app.add_subapp("/admin", create_admin_app())
    provide(app, UsersRepository, factory=UsersRepository)
    validate_views(app)
    return app
```

It checks every `InjectableView` of the application and of its sub-applications, and raises `MissingDependencyError`
or `UnresolvedAnnotationError`. It does not create any dependency, so it can be called before the application starts.

It has to be called for the root application. A sub-application does not know its parents, so its views would not find
classes which are provided to the root one.


## Examples

More runnable examples are in [examples](examples):

```bash
uv run -m examples.basic
uv run -m examples.nested_dependencies
uv run -m examples.factories
uv run -m examples.interfaces
uv run -m examples.resources
uv run -m examples.sub_apps
uv run pytest examples/testing
```


### Instances and factories

`provide()` takes the class and exactly one of two arguments:

- `instance` — an object which already exists;
- `factory` — the class itself, or any function which returns the object. Parameters of the function are injected by
  annotations too.

Use a function or `functools.partial` if the class needs something that can not be injected, like a string or a number.
Keyword arguments bound by `functools.partial` are passed as is, even if their classes are provided.

```python
from dataclasses import dataclass
from functools import partial

from aiohttp import web

from aiohttp_di import InjectableView, provide


@dataclass(frozen=True)
class Settings:
    sender: str


class EmailClient:
    def __init__(self, sender: str) -> None:
        self.sender = sender


class RequestsLimiter:
    def __init__(self, limit: int) -> None:
        self.limit = limit


def create_email_client(settings: Settings) -> EmailClient:
    return EmailClient(sender=settings.sender)


class InfoView(InjectableView):
    def __init__(self, request: web.Request, email_client: EmailClient, requests_limiter: RequestsLimiter) -> None:
        super().__init__(request)
        self.__email_client = email_client
        self.__requests_limiter = requests_limiter

    async def get(self) -> web.Response:
        return web.json_response({"sender": self.__email_client.sender, "limit": self.__requests_limiter.limit})


def main() -> None:
    app = web.Application()
    app.add_routes([web.view("/info", InfoView)])

    provide(app, Settings, instance=Settings(sender="noreply@example.com"))
    provide(app, EmailClient, factory=create_email_client)
    provide(app, RequestsLimiter, factory=partial(RequestsLimiter, limit=100))

    web.run_app(app)


if __name__ == "__main__":
    main()
```

Asynchronous and generator factories are not supported, see [Resources](#resources) for objects which are created
with `await` or have to be closed.


### Interfaces

The provided object does not have to be created by the class it is provided for. Views and services can depend on
an abstract class and know nothing about its implementation.

```python
from abc import ABC, abstractmethod

from aiohttp import web

from aiohttp_di import InjectableView, provide


class Storage(ABC):
    @abstractmethod
    async def read(self, key: str) -> str: ...


class MemoryStorage(Storage):
    async def read(self, key: str) -> str:
        return f"Value of {key}"


class StorageView(InjectableView):
    def __init__(self, request: web.Request, storage: Storage) -> None:
        super().__init__(request)
        self.__storage = storage

    async def get(self) -> web.Response:
        return web.Response(text=await self.__storage.read(self.request.match_info["key"]))


def main() -> None:
    app = web.Application()
    app.add_routes([web.view("/storage/{key}", StorageView)])

    provide(app, Storage, factory=MemoryStorage)  # type: ignore[type-abstract]

    web.run_app(app)


if __name__ == "__main__":
    main()
```

The comment is needed only for mypy: it
[does not allow](https://mypy.readthedocs.io/en/stable/error_code_list.html#safe-handling-of-abstract-type-object-types-type-abstract)
passing abstract classes as `type[T]`. You can disable the `type-abstract` error code in its settings instead.


### Resources

Use [cleanup context](https://docs.aiohttp.org/en/stable/web_advanced.html#cleanup-context) of aiohttp for objects which
have to be closed, or which are created with `await`. It is run before factories are called, so other classes can depend
on these objects.

```python
from collections.abc import AsyncIterator

from aiohttp import ClientSession, web

from aiohttp_di import InjectableView, provide


class GithubClient:
    def __init__(self, session: ClientSession) -> None:
        self.__session = session

    async def get_status(self) -> int:
        async with self.__session.get("https://api.github.com") as response:
            return response.status


class GithubView(InjectableView):
    def __init__(self, request: web.Request, github_client: GithubClient) -> None:
        super().__init__(request)
        self.__github_client = github_client

    async def get(self) -> web.Response:
        return web.json_response({"status": await self.__github_client.get_status()})


async def client_session(app: web.Application) -> AsyncIterator[None]:
    async with ClientSession() as session:
        provide(app, ClientSession, instance=session)
        yield


def main() -> None:
    app = web.Application()
    app.add_routes([web.view("/github", GithubView)])
    app.cleanup_ctx.append(client_session)

    provide(app, GithubClient, factory=GithubClient)

    web.run_app(app)


if __name__ == "__main__":
    main()
```

- At least one class has to be provided before the application starts, like `GithubClient` here. Otherwise `provide()`
  inside of the cleanup context raises `FrozenApplicationError`.
- Only the cleanup context is run before factories. Handlers of `on_startup` are run after them, so classes provided
  there can not be injected into services.
- `validate_views()` is called before the cleanup context is run, so it does not know about `ClientSession`. Views
  should depend on classes which are provided in advance, like `GithubClient`, otherwise `validate_views()` raises
  `MissingDependencyError`.


### Sub-applications

A view looks for its dependencies in its own application first, and then in the parent ones. So common dependencies can
be provided once, to the root application.

```python
from aiohttp import web

from aiohttp_di import InjectableView, provide, validate_views


class VisitsCounter:
    def __init__(self) -> None:
        self.value = 0


class ReportService:
    def build(self, visits: int) -> str:
        return f"Total visits: {visits}"


class ReportView(InjectableView):
    def __init__(
        self,
        request: web.Request,
        visits_counter: VisitsCounter,  # from the root application
        report_service: ReportService,  # from the admin application
    ) -> None:
        super().__init__(request)
        self.__visits_counter = visits_counter
        self.__report_service = report_service

    async def get(self) -> web.Response:
        return web.Response(text=self.__report_service.build(self.__visits_counter.value))


def main() -> None:
    admin = web.Application()
    admin.add_routes([web.view("/report", ReportView)])
    provide(admin, ReportService, factory=ReportService)

    app = web.Application()
    provide(app, VisitsCounter, factory=VisitsCounter)
    app.add_subapp("/admin", admin)
    validate_views(app)  # for the root application, so it sees all of them

    web.run_app(app)


if __name__ == "__main__":
    main()
```

- Call `provide()` for the sub-application before `add_subapp()`, because the latter freezes it. Otherwise
  `FrozenApplicationError` is raised.
- It works only for views. Services can depend only on classes which are provided to the same application.


### Testing

Provide a fake object instead of the real one, or create the view directly and pass the fake object to it:

```python
from aiohttp import web
from aiohttp.test_utils import make_mocked_request
from pytest_aiohttp import AiohttpClient

from aiohttp_di import InjectableView, provide


class UsersRepository:
    async def get_name(self) -> str:
        raise NotImplementedError  # a query to the database


class UserView(InjectableView):
    def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        return web.Response(text=await self.__users_repository.get_name())


class FakeUsersRepository(UsersRepository):
    async def get_name(self) -> str:
        return "Alice"


async def test_user_view(aiohttp_client: AiohttpClient) -> None:
    app = web.Application()
    app.add_routes([web.view("/user", UserView)])
    provide(app, UsersRepository, instance=FakeUsersRepository())
    client = await aiohttp_client(app)

    response = await client.get("/user")

    assert await response.text() == "Alice"


async def test_user_view_without_application() -> None:
    view = UserView(make_mocked_request("GET", "/user"), FakeUsersRepository())

    response = await view.get()

    assert response.text == "Alice"
```


### Together with aiohttp-docs

`InjectableView` can be combined with `BaseView` of [aiohttp-docs](https://github.com/mishaga/aiohttp-docs), put it
first in the list of base classes:

```python
from aiohttp import web
from aiohttp_docs import BaseView, Info, setup_docs
from pydantic import BaseModel

from aiohttp_di import InjectableView, provide, validate_views


class UserQuery(BaseModel):
    user_id: int


class User(BaseModel):
    id: int
    name: str


class UsersRepository:
    async def get(self, user_id: int) -> User:
        return User(id=user_id, name="Alice")


class UserView(InjectableView, BaseView):
    def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self, query: UserQuery) -> User:
        """Return the user."""
        return await self.__users_repository.get(query.user_id)


def main() -> None:
    app = web.Application()
    app.add_routes([web.view("/user", UserView)])
    provide(app, UsersRepository, factory=UsersRepository)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    validate_views(app)
    web.run_app(app)


if __name__ == "__main__":
    main()
```


## Errors

All exceptions are inherited from `DependencyError`.

| Exception                   | Reason                                                                | When it is raised                                                                               |
|-----------------------------|-----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| `DuplicateDependencyError`  | The class is provided to the same application twice                   | On the call of `provide()`                                                                      |
| `CircularDependencyError`   | Classes depend on each other                                          | On startup, the application does not start                                                      |
| `MissingDependencyError`    | The class is not provided, or the parameter is not annotated          | On startup for services, on `validate_views()` or on the request for views                      |
| `UnresolvedAnnotationError` | The class in the annotation is imported only under `if TYPE_CHECKING` | The same as `MissingDependencyError`                                                            |
| `AsynchronousFactoryError`  | The factory is a coroutine or an asynchronous generator function      | On the call of `provide()`, or on startup if the factory is an object with `async def __call__` |
| `GeneratorFactoryError`     | The factory is a generator function                                   | On the call of `provide()`, or on startup if the factory is an object whose `__call__` yields   |
| `FrozenApplicationError`    | The first class is provided after `add_subapp()` or after startup     | On the call of `provide()`                                                                      |

`AsynchronousFactoryError` and `GeneratorFactoryError` are also subclasses of `TypeError`, `FrozenApplicationError` is
a subclass of `RuntimeError`.
Besides, `provide()` raises `TypeError` if it gets both `instance` and `factory`, or none of them, or if the instance is
a coroutine which is not awaited.
