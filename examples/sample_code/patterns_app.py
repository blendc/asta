"""A file containing classic design pattern structures in Python.

Used to test singleton, factory, dataclass, and context manager detection.
"""



from __future__ import annotations



from contextlib import contextmanager

from dataclasses import dataclass

from typing import Any, NamedTuple





                                                                             

                       

                                                                             





class DatabaseConnection:

    """Classic Singleton pattern using __new__ override and _instance."""



    _instance = None



    def __new__(cls, *args, **kwargs):

        if not cls._instance:

            cls._instance = super().__new__(cls)

        return cls._instance



    def __init__(self, connection_string: str = "sqlite:///:memory:"):

        self.connection_string = connection_string





class SettingsManager:

    """Possible Singleton pattern with a class variable naming convention."""



    _instance: SettingsManager | None = None



    @classmethod

    def get_instance(cls) -> SettingsManager:

        if cls._instance is None:

            cls._instance = cls()

        return cls._instance





                                                                             

                     

                                                                             





class Animal:

    def speak(self) -> str:

        return "..."





class Dog(Animal):

    def speak(self) -> str:

        return "Woof!"





class Cat(Animal):

    def speak(self) -> str:

        return "Meow!"





def animal_factory(animal_type: str) -> Animal:

    """Factory function that returns animal instances."""

    if animal_type == "dog":

        return Dog()

    elif animal_type == "cat":

        return Cat()

    return Animal()





class Widget:

    pass





class WidgetFactory:

    """Abstract/grouped factory class with create_ methods."""



    def create_button(self) -> Widget:

        return Widget()



    def create_text_box(self) -> Widget:

        return Widget()





                                                                             

                     

                                                                             





class ResourceLock:

    """Custom context manager class."""



    def __init__(self, name: str):

        self.name = name



    def __enter__(self):

        print(f"Acquired lock on {self.name}")

        return self



    def __exit__(self, exc_type, exc_val, exc_tb):

        print(f"Released lock on {self.name}")

        return False                              





@contextmanager

def temporary_directory(dir_name: str):

    """Context manager using the generator decorator pattern."""

    print(f"Created temp dir: {dir_name}")

    try:

        yield dir_name

    finally:

        print(f"Cleaned up temp dir: {dir_name}")





                                                                             

                                

                                                                             





@dataclass(frozen=True)

class Point3D:

    """Immutable data container."""



    x: float

    y: float

    z: float





class Employee(NamedTuple):

    """NamedTuple representation of an employee."""



    id: int

    name: str

    department: str

