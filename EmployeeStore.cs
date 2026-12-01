using System.Text.Json;

namespace EmployeeManager;

// Single-process persistence. The lock protects concurrent HTTP requests.
public sealed class EmployeeStore
{
    private readonly string path;
    private readonly object gate = new();
    private List<Employee> employees;
    private static readonly JsonSerializerOptions Options = new() { WriteIndented = true };

    public EmployeeStore(string path)
    {
        this.path = path;
        employees = File.Exists(path)
            ? JsonSerializer.Deserialize<List<Employee>>(File.ReadAllText(path)) ?? throw new InvalidDataException("Invalid employee data")
            : [];
    }

    public Employee[] All()
    {
        lock (gate) return employees.OrderBy(e => e.Name).ToArray();
    }
    public Employee? Find(Guid id)
    {
        lock (gate) return employees.Find(e => e.Id == id);
    }
    public Employee Add(EmployeeInput input)
    {
        lock (gate)
        {
            var item = input.ToEmployee(Guid.NewGuid());
            Save([.. employees, item]);
            return item;
        }
    }
    public Employee? Update(Guid id, EmployeeInput input)
    {
        lock (gate)
        {
            if (!employees.Exists(e => e.Id == id)) return null;
            var item = input.ToEmployee(id);
            Save(employees.Select(e => e.Id == id ? item : e).ToList());
            return item;
        }
    }
    public bool Delete(Guid id)
    {
        lock (gate)
        {
            if (!employees.Exists(e => e.Id == id)) return false;
            Save(employees.Where(e => e.Id != id).ToList());
            return true;
        }
    }

    private void Save(List<Employee> next)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        var temporary = path + ".tmp";
        try
        {
            File.WriteAllText(temporary, JsonSerializer.Serialize(next, Options));
            File.Move(temporary, path, overwrite: true);
            employees = next;
        }
        finally
        {
            if (File.Exists(temporary)) File.Delete(temporary);
        }
    }
}
