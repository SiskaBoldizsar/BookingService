package hu.the.booking_service.dto;

import jakarta.validation.constraints.FutureOrPresent;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import java.time.LocalDate;

public class BookingRequest {

    @NotBlank(message = "A név megadása kötelező!")
    private String name;

    @NotNull(message = "A dátum megadása kötelező!")
    @FutureOrPresent(message = "Csak mai vagy jövőbeli időpont foglalható!") // Extra védelem: ne lehessen a múltba foglalni
    private LocalDate date; 

    @NotNull(message = "Az időpont megadása kötelező!")
    @Pattern(regexp = "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$", message = "Az idő formátuma ÓÓ:PP legyen (pl. 14:30)")
    private String time;

    // Getterek és Setterek
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    
    public LocalDate getDate() { return date; } // Új getter
    public void setDate(LocalDate date) { this.date = date; } // Új setter
    
    public String getTime() { return time; }
    public void setTime(String time) { this.time = time; }
}