using EmployeeManager;
using Microsoft.AspNetCore.Http.HttpResults;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton(new EmployeeStore(Path.Combine(builder.Environment.ContentRootPath, "App_Data", "employees.json")));
var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles();

var api = app.MapGroup("/api/employees");
api.MapGet("/", (EmployeeStore store) => store.All());
api.MapGet("/{id:guid}", (Guid id, EmployeeStore store) =>
    store.Find(id) is Employee employee ? Results.Ok(employee) : Results.NotFound());
api.MapPost("/", (EmployeeInput input, EmployeeStore store) =>
{
    var errors = input.Validate();
    if (errors.Count != 0) return Results.ValidationProblem(errors);
    var employee = store.Add(input);
    return Results.Created($"/api/employees/{employee.Id}", employee);
});
api.MapPut("/{id:guid}", (Guid id, EmployeeInput input, EmployeeStore store) =>
{
    var errors = input.Validate();
    if (errors.Count != 0) return Results.ValidationProblem(errors);
    return store.Update(id, input) is Employee employee ? Results.Ok(employee) : Results.NotFound();
});
api.MapDelete("/{id:guid}", (Guid id, EmployeeStore store) =>
    store.Delete(id) ? Results.NoContent() : Results.NotFound());

app.Run();
