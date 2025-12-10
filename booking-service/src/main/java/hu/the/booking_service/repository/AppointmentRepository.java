package hu.the.booking_service.repository;

import hu.the.booking_service.model.Appointment;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDateTime;
import java.util.List;

public interface AppointmentRepository extends JpaRepository<Appointment, Long> {
    
    List<Appointment> findByAppointmentTimeBetween(LocalDateTime start, LocalDateTime end);
}