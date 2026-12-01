using System.ComponentModel.DataAnnotations;

namespace EmployeeManager;

public sealed record Employee(Guid Id, string Name, string Email, string Department, string Role);
public sealed record EmployeeInput(string? Name, string? Email, string? Department, string? Role)
{
    public Dictionary<string, string[]> Validate()
    {
        var errors = new Dictionary<string, string[]>();
        Check("name", Name, 100);
        Check("email", Email, 254);
        Check("department", Department, 80);
        Check("role", Role, 80);
        if (!errors.ContainsKey("email") && !new EmailAddressAttribute().IsValid(Email!.Trim()))
            errors["email"] = ["Enter a valid email address."];
        return errors;

        void Check(string key, string? value, int limit)
        {
            if (string.IsNullOrWhiteSpace(value) || value.Trim().Length > limit)
                errors[key] = [$"Required; maximum {limit} characters."];
        }
    }

    public Employee ToEmployee(Guid id) =>
        new(id, Name!.Trim(), Email!.Trim(), Department!.Trim(), Role!.Trim());
}
