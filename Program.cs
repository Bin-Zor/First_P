using EmployeeManager;

var builder = WebApplication.CreateBuilder(args);
builder.WebHost.ConfigureKestrel(options => options.Limits.MaxRequestBodySize = 16 * 1024);
var dataFile = builder.Configuration["PeopleDesk:DataFile"]
    ?? Path.Combine(builder.Environment.ContentRootPath, "App_Data", "employees.json");
builder.Services.AddSingleton(new EmployeeStore(Path.GetFullPath(dataFile)));
var app = builder.Build();
app.Use(async (context, next) =>
{
    var headers = context.Response.Headers;
    headers["X-Content-Type-Options"] = "nosniff";
    headers["X-Frame-Options"] = "DENY";
    headers["Referrer-Policy"] = "no-referrer";
    headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'";
    if (context.Request.Path.StartsWithSegments("/api"))
        headers["Cache-Control"] = "no-store";
    await next();
});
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
