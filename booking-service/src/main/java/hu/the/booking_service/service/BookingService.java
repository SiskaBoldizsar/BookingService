package hu.the.booking_service.service;

import hu.the.booking_service.model.Appointment;
import hu.the.booking_service.repository.AppointmentRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.List;

@Service
public class BookingService {

    @Autowired
    private AppointmentRepository repository;

    public List<Appointment> getAllAppointments() {
        return repository.findAll();
    }
    
    public List<Appointment> getAppointmentsForDay(LocalDate date) {
        // A nap eleje: 00:00:00
        LocalDateTime startOfDay = date.atStartOfDay();
        // A nap vége: 23:59:59
        LocalDateTime endOfDay = date.atTime(LocalTime.MAX);
        
        return repository.findByAppointmentTimeBetween(startOfDay, endOfDay);
    }

    public Appointment createAppointment(Appointment appointment) {
        appointment.setId(null); 

        LocalDateTime newStart = appointment.getAppointmentTime();
        
        LocalDateTime newEnd = newStart.plusHours(1).minusSeconds(1);

        List<Appointment> conflict = repository.findByAppointmentTimeBetween(newStart, newEnd);
        
        LocalDateTime searchStart = newStart.minusHours(1).plusSeconds(1);
        LocalDateTime searchEnd = newStart.plusHours(1).minusSeconds(1);
        
        List<Appointment> overlaps = repository.findByAppointmentTimeBetween(searchStart, searchEnd);

        if (!overlaps.isEmpty()) {
            throw new RuntimeException("Ez az időpont ütközik egy meglévő foglalással (1 órás idősávok vannak)!");
        }
        
        return repository.save(appointment);
    }
    
    public boolean existsById(Long id) {
        return repository.existsById(id);
    }

    public void deleteBooking(Long id) {
        repository.deleteById(id);
    }
}