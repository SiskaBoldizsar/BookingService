package hu.the.booking_service.controller;

import hu.the.booking_service.model.Appointment;
import hu.the.booking_service.service.BookingService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.List;
import hu.the.booking_service.dto.BookingRequest;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/bookings")
@Tag(name = "Időpontfoglalás", description = "Foglalások lekérdezése és új foglalások rögzítése")
public class BookingController {

    @Autowired
    private BookingService service;

    @Operation(summary = "Foglalások listázása", description = "Listázza az összes foglalást, vagy szűr adott napra.")
    @GetMapping
    public List<Appointment> getAppointments(
            @RequestParam(required = false) LocalDate date // pl: ?date=2023-12-25
    ) {
        if (date != null) {
            return service.getAppointmentsForDay(date);
        }
        return service.getAllAppointments();
    }

    @Operation(summary = "Új időpont foglalása", description = "Dátum és óra:perc alapján foglal.")
    @PostMapping
    public ResponseEntity<?> createBooking(@Valid @RequestBody BookingRequest request) {
        try {
            // 1. Átalakítás: Szöveges idő (pl. "14:30")
            LocalTime timePart = LocalTime.parse(request.getTime());
            
            // 2. Kombinálás: A BEKÜLDÖTT DÁTUM + a kapott idő
            LocalDateTime fullDateTime = LocalDateTime.of(request.getDate(), timePart);

            // 3. Entity létrehozása
            Appointment appointment = new Appointment();
            appointment.setClientName(request.getName());
            appointment.setAppointmentTime(fullDateTime);
            
            // 4. Mentés
            Appointment saved = service.createAppointment(appointment);
            
            return ResponseEntity.status(201).body(saved);
        } catch (RuntimeException e) {
            return ResponseEntity.status(400).body(e.getMessage());
        }
    }
    
    @Operation(summary = "Foglalás törlése", description = "Véglegesen töröl egy foglalást az ID alapján.")
    @DeleteMapping("/{id}") // Ez kezeli a DELETE kéréseket, pl: /api/bookings/5
    public ResponseEntity<?> deleteBooking(@PathVariable Long id) {
        // Ellenőrizzük, létezik-e
        if (!service.existsById(id)) {
            return ResponseEntity.status(404).body("A foglalás nem található ezzel az ID-val: " + id);
        }
        
        service.deleteBooking(id);
        return ResponseEntity.noContent().build(); // 204 No Content - ez a szabványos válasz sikeres törlésnél
    }
}