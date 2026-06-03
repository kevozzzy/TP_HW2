class Ingredient:
    def __init__(self, name: str, quantity: float, unit: str):
        self.name = name
        self.quantity = quantity
        self.unit = unit
    
    @property
    def quantity(self):
        return self._quantity
    
    @quantity.setter
    def quantity(self, value):
        value = float(value)
        if value <= 0:
            raise ValueError("Количество должно быть положительным")
        self._quantity = value

    def __str__(self):
        return f"{self.name}: {self.quantity} {self.unit}"

    def __repr__(self):
        return f"Ingredient('{self.name}', {self.quantity}, '{self.unit}')"

    def __eq__(self, other):
        if not isinstance(other, Ingredient):
            return False
        if self.name == other.name and self.unit == other.unit:
            return True
        return False


class Recipe:
    def __init__(self, title: str, ingredients=None):
        self.title = title
        self.ingredients = []
        if ingredients is not None:
            for ingredient in ingredients:
                self.add_ingredient(ingredient)

    def add_ingredient(self, ingredient):
        for existing_ingredient in self.ingredients:
            if existing_ingredient == ingredient:
                existing_ingredient.quantity += ingredient.quantity
                return
        self.ingredients.append(ingredient)

    @staticmethod
    def is_valid_ratio(ratio):
        return isinstance(ratio, (int, float)) and ratio > 0

    def scale(self, ratio: float):
        if not self.is_valid_ratio(ratio):
            raise ValueError("Коэффициент масштабирования должен быть положительным")
        scaled_recipe = Recipe(self.title)
        for ingredient in self.ingredients:
            scaled_ingredient = Ingredient(
                ingredient.name,
                ingredient.quantity * ratio,
                ingredient.unit,
            )
            scaled_recipe.add_ingredient(scaled_ingredient)
        return scaled_recipe

    def __len__(self):
        return len(self.ingredients)

    def __str__(self):
        text = f"{self.title}:"
        for ingredient in self.ingredients:
            text += f"\n{ingredient}"
        return text


class ShoppingList:
    def __init__(self):
        self._items = []

    def add_recipe(self, recipe: Recipe, portions: float):
        if portions <= 0:
            raise ValueError("Количество порций должно быть положительным")
        scaled_recipe = recipe.scale(portions)
        for ingredient in scaled_recipe.ingredients:
            self._items.append((ingredient, recipe.title))
    
    def remove_recipe(self, title: str):
        self._items = [
            item
            for item in self._items
            if item[1] != title
        ]
    
    def get_list(self):
        ingredients_dict = {}

        for item in self._items:
            ingredient = item[0]
            key = (ingredient.name, ingredient.unit)

            if key in ingredients_dict:
                ingredients_dict[key] += ingredient.quantity
            else:
                ingredients_dict[key] = ingredient.quantity
        
        result = []

        for key, quantity in ingredients_dict.items():
            name, unit = key
            result.append(Ingredient(name, quantity, unit))

        result.sort(key=lambda ingredient: ingredient.name)
        return result
    
    def __add__(self, other):
        new_shopping_list = ShoppingList()
        new_shopping_list._items = self._items + other._items
        return new_shopping_list


class DietaryRecipe(Recipe):
    def __init__(self, title: str, diet_type: str, ingredients=None):
        super().__init__(title, ingredients)
        self.diet_type = diet_type
    
    def scale(self, ratio):
        scaled_recipe = super().scale(ratio)
        return DietaryRecipe(scaled_recipe.title, self.diet_type, scaled_recipe.ingredients)
    
    def __str__(self):
        parent_text = super().__str__()
        return f"[{self.diet_type}] {parent_text}"
