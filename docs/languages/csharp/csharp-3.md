---
id: functions-in-csharp
sidebar_position: 3
title: "Functions in C#"
sidebar_label: "Functions in C#"
---

# Functions in C#

Functions, also known as methods, in C# are blocks of code that perform a specific task. They help modularize code and promote reusability.

## Video Explanation

<LiteYouTubeEmbed
  id="IPpEefuFiVM"
  params="autoplay=1&autohide=1&showinfo=0&rel=0"
  title="C# methods 📞"
  lazyLoad={true}
  webp
/>

---

## 1. Structure of a Function

The basic structure of a function in C# includes an access modifier, return type, name, parameters (optional), and a body.

```csharp
[access_modifier] return_type FunctionName([parameters]) {
    // Function body
}
```

### Example:

```csharp
public int Add(int a, int b) {
    return a + b;
}
```

---

## 2. Access Modifiers

C# functions use access modifiers to control their visibility and accessibility:

- **public**: Accessible from any class.
- **private**: Accessible only within the containing class.
- **protected**: Accessible within the containing class and derived classes.
- **internal**: Accessible within the same assembly.
- **protected internal**: Accessible within the same assembly or derived classes.

---

## 3. Return Types

A function in C# can have any data type as its return type or be `void` if it returns no value.

### Example:

```csharp
public int Multiply(int x, int y) {
    return x * y; // returns an integer
}

public void DisplayMessage() {
    Console.WriteLine("Hello, World!"); // returns no value
}
```

---

## 4. Parameters and Arguments

Functions can take parameters as input. Parameters are defined in the function signature, and arguments are the actual values passed.

### Example:

```csharp
public int Subtract(int a, int b) {
    return a - b;
}

// Usage
int result = Subtract(10, 5); // Passes 10 and 5 as arguments
```

---

## 5. Method Overloading

Method overloading allows multiple methods to have the same name but different parameters.

### Example:

```csharp
public int Add(int a, int b) {
    return a + b;
}

public double Add(double a, double b) {
    return a + b;
}
```

---

## 6. Static Methods

Static methods belong to the class rather than an instance and can be called directly using the class name.

### Example:

```csharp
public static void PrintMessage() {
    Console.WriteLine("This is a static method.");
}

// Usage
ClassName.PrintMessage();
```

---

## 7. Recursive Functions

A recursive function is one that calls itself until a base condition is met.

### Example:

```csharp
public int Factorial(int n) {
    if (n <= 1) return 1;
    return n * Factorial(n - 1);
}
```

---

## 8. Lambda Expressions

Lambda expressions provide a concise syntax to define anonymous functions.

### Example:

```csharp
Func<int, int> square = x => x * x;
Console.WriteLine(square(5)); // Outputs: 25
```

---

## 9. Async Functions

Async functions allow asynchronous programming, making use of the `async` and `await` keywords.

### Example:

```csharp
public async Task<string> GetDataAsync() {
    await Task.Delay(1000); // Simulates asynchronous operation
    return "Data loaded";
}
```

---

## 10. What Gets Copied When You Call a Function

By default, C# passes an argument **by value**: the parameter gets a copy of what the variable holds. An `int` variable holds the number itself. An array variable holds a **reference** to the array, so only the reference is copied, not the elements.

The program below starts with the article's `Subtract(10, 5)` and `square(5)` calls, then shows what each kind of call can change. It runs with `dotnet run Program.cs` (.NET 10 or newer).

```csharp
using System;

int Subtract(int a, int b) { return a - b; }
void ChangeNumber(int n) { n = 99; }
void ChangeByRef(ref int n) { n = 99; }
void ChangeFirst(int[] items) { items[0] = 99; }
void ReplaceArray(int[] items) { items = new int[] { 7 }; }
int Factorial(int n) { if (n <= 1) return 1; return n * Factorial(n - 1); }
Func<int, int> square = x => x * x;

Console.WriteLine($"Subtract(10, 5) = {Subtract(10, 5)}");
Console.WriteLine($"square(5) = {square(5)}");

int number = 5;
ChangeNumber(number);
Console.WriteLine($"after ChangeNumber: {number}");
ChangeByRef(ref number);
Console.WriteLine($"after ChangeByRef: {number}");

int[] data = { 1, 2, 3 };
ChangeFirst(data);
Console.WriteLine($"after ChangeFirst: {string.Join(",", data)}");
ReplaceArray(data);
Console.WriteLine($"after ReplaceArray: {string.Join(",", data)}");

// Boundary case: 0 is already a base case
Console.WriteLine($"Factorial(0) = {Factorial(0)}");

// Experiment: how much new memory does each call need for 1,000,000 ints?
int[] big = new int[1_000_000];
long before = GC.GetAllocatedBytesForCurrentThread();
ChangeFirst(big);
long passed = GC.GetAllocatedBytesForCurrentThread() - before;
before = GC.GetAllocatedBytesForCurrentThread();
ChangeFirst((int[])big.Clone());
long cloned = GC.GetAllocatedBytesForCurrentThread() - before;
Console.WriteLine($"passing the array allocated under 1 KB: {passed < 1024}");
Console.WriteLine($"cloning it first allocated at least 4,000,000 bytes: {cloned >= 4_000_000}");
```

Output:

```text
Subtract(10, 5) = 5
square(5) = 25
after ChangeNumber: 5
after ChangeByRef: 99
after ChangeFirst: 99,2,3
after ReplaceArray: 99,2,3
Factorial(0) = 1
passing the array allocated under 1 KB: True
cloning it first allocated at least 4,000,000 bytes: True
```

| Call | What the function receives | Does the caller see the change? |
|------|----------------------------|---------------------------------|
| `ChangeNumber(number)` | a copy of the number | No |
| `ChangeByRef(ref number)` | the caller's variable itself | Yes |
| `ChangeFirst(data)` | a copy of the reference to the same array | Yes, the elements are shared |
| `ReplaceArray(data)` | a copy of the reference | No, only the copy points to the new array |

**Time and space:**

- `Add`, `Subtract`, `Multiply` and `square` do one operation, so their time and extra space are O(1). There is nothing worth benchmarking.
- Passing an array is O(1) however long it is, because only the reference is copied. `Clone()` copies every element, so it is O(n) in time and space: 1,000,000 ints of 4 bytes each.
- `Factorial(n)` makes `n` nested calls for `n >= 1`, so it takes O(n) time and O(n) stack space. Its `int` result is only correct up to `n = 12`, because `13!` does not fit in an `int`.

---

## Summary

Functions are essential in C# for creating reusable, organized, and maintainable code. Understanding the types, access modifiers, and usage of functions will enhance your programming capabilities.

Happy coding!
